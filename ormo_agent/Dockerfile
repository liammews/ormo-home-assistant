# The Ormo agent, from its signed release image, on Alpine with a small start script.
# Both images are pinned by digest; Home Assistant builds this on the machine.
ARG BUILD_FROM
FROM ghcr.io/liammews/ormo-agent:0.10.0@sha256:c07b552c21bed593e6a863487dfecffd2db034469d9afca5e65e7c9c546a380c AS agent

FROM alpine:3.25.0@sha256:69447917796609cfd4bc55d0e4989e311549510ca3c5ee4eb768e25dce5f78bc
RUN apk add --no-cache jq
COPY --from=agent /usr/local/bin/ormo-agent /usr/local/bin/ormo-agent
COPY run.sh /run.sh
RUN chmod 0755 /run.sh
ENTRYPOINT ["/run.sh"]
