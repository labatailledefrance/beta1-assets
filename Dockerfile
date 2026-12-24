# syntax=docker/dockerfile:1
# Assets du jeu : téléchargement (`assets telecharger`) puis conversion
# (`assets convertir`) dans un Job du chart `game`. Bases durcies de Docker
# (dhi.io), épinglées par digest ; exécution non root, sans gestionnaire de
# paquets. Le manifeste est compilé dans `assets` : le digest de l'image fixe
# les assets d'une publication, comme pour la chaîne de données (H-06).

FROM dhi.io/rust:1.100.1-debian13-dev@sha256:03c691a4ccdffe25fe82e22e8732cc33a2322d6ed4981ad51e6f7a9758c07326 AS construction
WORKDIR /src
COPY . .
RUN --mount=type=cache,target=/root/.cargo/registry \
    --mount=type=cache,target=/root/.cargo/git \
    cargo build --release --locked --bins \
 && install -D target/release/assets /opt/assets/assets

# Blender officiel (sorties identiques à P-26 avec la 5.3.0), vérifié par le
# SHA-256 publié sur download.blender.org (miroirs officiels en repli). Même sans fenêtre (`-b`), il charge
# X11, xkbcommon, Vulkan et GL : paquets du dépôt de DHI, versions exactes
# (init-system-helpers : `update-rc.d`, appelé par x11-common). curl et libgl1
# exigent leurs bibliothèques à la même version : épinglées avec eux, sinon apt
# prend la plus récente et l'installation échoue.
FROM dhi.io/debian-base:trixie-dev@sha256:c0157ccf600227f3f7dd2e58136f4b924f32292773284d13496913ca43fd3258 AS blender
ARG BLENDER_VERSION=5.3.0
ARG BLENDER_SHA256=dacb8264197a3f7fda6001285a5a506fc97ee943881261c2c3bd63c882f22e05
SHELL ["/bin/bash", "-euo", "pipefail", "-c"]
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      init-system-helpers=1.69~deb13u1+dhi1 \
      ca-certificates=20250419+deb13u1+dhi0 \
      curl=8.14.1-2+deb13u7+dhi5 \
      libcurl4t64=8.14.1-2+deb13u7+dhi5 \
      xz-utils=5.8.1-1+deb13u2+dhi0 \
      libx11-6=2:1.8.12-1+deb13u0+dhi1 \
      libxrender1=1:0.9.12-1+deb13u0+dhi1 \
      libxfixes3=1:6.0.0-2+deb13u0+dhi1 \
      libxi6=2:1.8.2-1+deb13u0+dhi1 \
      libxkbcommon0=1.7.0-2+deb13u0+dhi0 \
      libvulkan1=1.4.309.0-1+deb13u0+dhi0 \
      libxcb1=1.17.0-2+deb13u0+dhi3 \
      libxext6=2:1.3.4-1+deb13u0+dhi1 \
      libsm6=2:1.2.6-1+deb13u0+dhi0 \
      libice6=2:1.1.1-1+deb13u0+dhi0 \
      libgl1=1.7.0-1+deb13u0+dhi1 \
      libglvnd0=1.7.0-1+deb13u0+dhi1 \
      libglx0=1.7.0-1+deb13u0+dhi1 \
      libxau6=1:1.0.11-1+deb13u0+dhi0 \
      libxdmcp6=1:1.1.5-1+deb13u0+dhi0 \
      libuuid1=2.41.5-0+deb13u1+dhi3 \
      libstdc++6=14.2.0-19+deb13u0+dhi9 \
 && rm -rf /var/lib/apt/lists/*
# download.blender.org refuse parfois les machines de GitHub (403) : repli sur
# des miroirs de la liste officielle. Le SHA-256 fixé plus haut garantit
# l'archive, quel que soit le miroir qui l'a servie.
RUN chemin="release/Blender${BLENDER_VERSION%.*}/blender-${BLENDER_VERSION}-linux-x64.tar.xz" \
 && for hote in download.blender.org/ mirrors.ocf.berkeley.edu/blender/ ftp.halifax.rwth-aachen.de/blender/; do \
      curl -fsSL --proto '=https' --retry 2 -o /tmp/blender.tar.xz "https://${hote}${chemin}" && break; \
      rm -f /tmp/blender.tar.xz; \
    done \
 && echo "${BLENDER_SHA256}  /tmp/blender.tar.xz" | sha256sum -c - \
 && mkdir -p /opt/blender \
 && tar -xJf /tmp/blender.tar.xz --strip-components=1 -C /opt/blender \
 && rm /tmp/blender.tar.xz
# Paquets Python embarqués par Blender et inutiles aux scripts de conversion
# (bpy, mathutils et bibliothèque standard seulement) : pip, setuptools et
# leurs copies embarquées, client HTTP, docutils. Retirés : ils portent des
# vulnérabilités connues (trivy) et ne servent qu'aux extensions en ligne.
RUN shopt -s nullglob \
 && sp=$(echo /opt/blender/[0-9]*/python/lib/python3*/site-packages) \
 && rm -rf "$sp"/{pip,pip-*.dist-info,setuptools,setuptools-*.dist-info,pkg_resources,_distutils_hack} \
      "$sp"/{distutils-precedence.pth,requests,requests-*.dist-info,urllib3,urllib3-*.dist-info} \
      "$sp"/{certifi,certifi-*.dist-info,idna,idna-*.dist-info,charset_normalizer,charset_normalizer-*.dist-info} \
      "$sp"/{docutils,docutils-*.dist-info} \
 && test -d "$sp/numpy" && ! test -e "$sp/pip" && ! test -e "$sp/urllib3"
# Bibliothèques système dont Blender et ses modules dépendent, hors glibc
# (fournie par l'image d'exécution) : copiées dans /opt/lib-sys.
RUN mkdir -p /opt/lib-sys \
 && find /opt/blender -type f \( -name blender -o -name '*.so' -o -name '*.so.*' \) -print0 \
  | xargs -0 -n 50 ldd 2>/dev/null \
  | awk '$2 == "=>" && $3 ~ /^\// {print $3}' | sort -u \
  | grep -v -E '^/opt/blender/' \
  | grep -v -E '/(libc|libm|libmvec|libdl|librt|libpthread|libutil|libresolv|libgcc_s|ld-linux-x86-64)\.so' \
  | xargs -r cp -L -t /opt/lib-sys/ \
 && ls /opt/lib-sys

FROM dhi.io/debian-base:trixie@sha256:91aacc159d3e46e693c01ff59352811352ebf87c9a1ad520e54684ef0fc4f008
COPY --from=blender /opt/blender /opt/blender
COPY --from=blender /opt/lib-sys /opt/lib-sys
COPY --from=construction /opt/assets/assets /opt/assets/assets
COPY blender/ /opt/assets/blender/
# Blender écrit sa configuration sous $HOME : /tmp, un emptyDir dans le Job.
ENV LD_LIBRARY_PATH=/opt/lib-sys HOME=/tmp
# Utilisateur « nonroot » de l'image de base, explicite.
USER 65532:65532
ENTRYPOINT ["/opt/assets/assets"]
