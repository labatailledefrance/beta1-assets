//! Encodeur PNG minimal : RGBA 8 bits, sans filtre, flux zlib en blocs non
//! compressés. Assez pour des icônes provisoires de quelques kilo-octets, sans
//! dépendance de plus.

/// CRC-32 (polynôme de PNG et de zlib).
fn crc32(octets: &[u8]) -> u32 {
    let mut c = 0xffff_ffffu32;
    for &o in octets {
        c ^= u32::from(o);
        for _ in 0..8 {
            c = if c & 1 != 0 { 0xedb8_8320 ^ (c >> 1) } else { c >> 1 };
        }
    }
    !c
}

fn adler32(octets: &[u8]) -> u32 {
    let (mut a, mut b) = (1u32, 0u32);
    for &o in octets {
        a = (a + u32::from(o)) % 65_521;
        b = (b + a) % 65_521;
    }
    (b << 16) | a
}

fn bloc(sortie: &mut Vec<u8>, genre: &[u8; 4], donnees: &[u8]) {
    sortie.extend((donnees.len() as u32).to_be_bytes());
    let debut = sortie.len();
    sortie.extend(genre);
    sortie.extend(donnees);
    let crc = crc32(&sortie[debut..]);
    sortie.extend(crc.to_be_bytes());
}

/// PNG d'une image RGBA de `largeur` × `hauteur`.
pub fn encoder(largeur: u32, hauteur: u32, rgba: &[u8]) -> Vec<u8> {
    assert_eq!(rgba.len(), (largeur * hauteur * 4) as usize, "taille de l'image");
    let mut brut = Vec::with_capacity(rgba.len() + hauteur as usize);
    for ligne in rgba.chunks_exact(largeur as usize * 4) {
        brut.push(0);
        brut.extend(ligne);
    }
    let mut z = vec![0x78, 0x01];
    let morceaux: Vec<&[u8]> = brut.chunks(65_535).collect();
    for (k, m) in morceaux.iter().enumerate() {
        z.push(u8::from(k + 1 == morceaux.len()));
        z.extend((m.len() as u16).to_le_bytes());
        z.extend((!(m.len() as u16)).to_le_bytes());
        z.extend(*m);
    }
    z.extend(adler32(&brut).to_be_bytes());
    let mut o = b"\x89PNG\r\n\x1a\n".to_vec();
    let mut ihdr = Vec::with_capacity(13);
    ihdr.extend(largeur.to_be_bytes());
    ihdr.extend(hauteur.to_be_bytes());
    ihdr.extend([8, 6, 0, 0, 0]);
    bloc(&mut o, b"IHDR", &ihdr);
    bloc(&mut o, b"IDAT", &z);
    bloc(&mut o, b"IEND", &[]);
    o
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn sommes_connues() {
        assert_eq!(crc32(b"IEND"), 0xae42_6082);
        assert_eq!(adler32(b"Wikipedia"), 0x11e6_0398);
    }

    #[test]
    fn entete_et_fin() {
        let p = encoder(2, 2, &[255; 16]);
        assert_eq!(&p[..8], b"\x89PNG\r\n\x1a\n");
        assert_eq!(&p[12..16], b"IHDR");
        assert_eq!(&p[p.len() - 8..p.len() - 4], b"IEND");
    }
}
