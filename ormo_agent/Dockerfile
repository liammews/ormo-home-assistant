# The Ormo agent, from its signed release image, on Alpine with a small start script.
# Both images are pinned by digest; Home Assistant builds this on the machine.
ARG BUILD_FROM
FROM ghcr.io/liammews/ormo-agent:0.9.2@sha256:c016d6d4bc39d06521e922799cc0804add2186f51dc44cc5af9dfb9a22df9cc1 AS agent

FROM alpine:3.25.0@sha256:69447917796609cfd4bc55d0e4989e311549510ca3c5ee4eb768e25dce5f78bc
RUN apk add --no-cache jq
COPY --from=agent /usr/local/bin/ormo-agent /usr/local/bin/ormo-agent
COPY run.sh /run.sh
RUN chmod 0755 /run.sh
ENTRYPOINT ["/run.sh"]
