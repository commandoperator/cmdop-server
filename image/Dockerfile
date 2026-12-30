# This only copies published files into an empty image: nothing is compiled here, and it is not the server's source.
# fetch.py gets the program from install.cmdop.ai and stops unless CMDOP's signature names exactly this file.
FROM scratch
ARG TARGETARCH
COPY ${TARGETARCH}/cmdop-server /cmdop-server
COPY ca-certificates.crt /etc/ssl/certs/ca-certificates.crt
COPY NOTICES.txt /NOTICES.txt
COPY TERMS.txt /TERMS.txt
COPY --chown=47120:47120 --chmod=0700 own /
VOLUME /data
USER 47120:47120
EXPOSE 443
ENV PATH=/ CMDOP_SERVER_DATA_DIR=/data CMDOP_SERVER_LISTEN=127.0.0.1:7700 CMDOP_SERVER_START=/cmdop-server
ENTRYPOINT ["/cmdop-server"]
CMD ["serve"]
