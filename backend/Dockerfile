# Compile server image. Not built or deployed by the project (no Docker on the dev machine): `docker build -t iot-compile backend`.
FROM python:3.12-slim-bookworm
ARG CLI_VERSION=1.2.0
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && curl -fsSL https://github.com/arduino/arduino-cli/releases/download/v${CLI_VERSION}/arduino-cli_${CLI_VERSION}_Linux_64bit.tar.gz | tar -xz -C /usr/local/bin arduino-cli
RUN useradd -m -u 10001 compiler
USER compiler
ENV HOME=/home/compiler ARDUINO_DIRECTORIES_USER=/home/compiler/Arduino BUILD_CACHE=/home/compiler/core-cache
COPY --chown=compiler libraries.txt /tmp/libraries.txt
# cores and libraries at exact versions; nothing is installed at run time
RUN arduino-cli config init \
 && arduino-cli config set board_manager.additional_urls https://github.com/earlephilhower/arduino-pico/releases/download/global/package_rp2040_index.json \
 && arduino-cli core update-index \
 && arduino-cli core install arduino:avr@1.8.6 rp2040:rp2040@6.5.0 \
 && grep -v '^#' /tmp/libraries.txt | while IFS= read -r l; do arduino-cli lib install "$l"; done
COPY --chown=compiler compile_server.py /app/compile_server.py
# warm the core caches so the first visitor does not pay for them
RUN mkdir -p /tmp/w/w && echo 'void setup(){} void loop(){}' > /tmp/w/w/w.ino \
 && for f in arduino:avr:uno arduino:avr:mega:cpu=atmega2560 rp2040:rp2040:rpipico; do arduino-cli compile --fqbn $f --build-cache-path $BUILD_CACHE /tmp/w/w; done
ENV HOST=0.0.0.0 PORT=8787
EXPOSE 8787
CMD ["python", "/app/compile_server.py"]
