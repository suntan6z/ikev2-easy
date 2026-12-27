# The VPN image already has the certificate tools this needs (certutil, crlutil, ipsec), in the
# version that fits the running VPN. The installer passes the image your VPN uses.
ARG VPN_IMAGE=hwdsl2/ipsec-vpn-server:latest
FROM ${VPN_IMAGE}
RUN if command -v apk >/dev/null; then apk add --no-cache python3 libqrencode-tools; \
    else apt-get update && apt-get install -y --no-install-recommends python3 qrencode && rm -rf /var/lib/apt/lists/*; fi
# Named one by one, because the page offers its source to everybody: nothing else in this folder may get in
COPY manager.py install.sh Dockerfile .dockerignore compose.dashboard.yml compose.full.yml compose.build.yml ikev2-easy.service LICENSE NOTICE.md README.md SECURITY.md /app/
COPY www /app/www
COPY licenses /app/licenses
EXPOSE 8080
ENTRYPOINT ["python3", "-I", "-u", "/app/manager.py"]
CMD []
