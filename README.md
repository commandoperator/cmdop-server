# CMDOP server

Run the server of [CMDOP](https://cmdop.ai) on your own Linux machine. Your AI agents (ChatGPT, Claude, Codex and others) reach your computers through it, under
your own name.

**It costs nothing. It is not open source.** This repository holds the files that start it with Docker, not its source.
The image is made [here](.github/workflows/image.yml), from the signed programs that CMDOP publishes. [Terms](https://cmdop.ai/legal/server)

> **Two images, two jobs**
>
> - `ghcr.io/commandoperator/cmdop-server`, this one: the **server** that your computers connect to. It needs a name of yours and port 443.
> - [`ghcr.io/commandoperator/cmdop`](https://github.com/commandoperator/cmdop-docker): a **computer** in a container, for your agents to work in. It needs no open port.
>
> Not sure? Take the second. CMDOP already runs a server for you.

This is an **early version**. Do not make it the only way to a computer that you must reach.

## Start it

You need a Linux machine that stays on, with Docker; a name such as `cmdop.example.com` that leads to it; and port 443 open and used by nothing else.

1. Get the files:

   ```sh
   git clone https://github.com/commandoperator/cmdop-server.git
   cd cmdop-server
   ```

2. In `server.toml`, write your own name. Then read the [terms of Let's Encrypt](https://letsencrypt.org/repository/), who give the certificate, and set `accept_terms = true`
   if you agree.

3. Start it, and make yourself the owner:

   ```sh
   docker compose up -d
   docker compose exec server cmdop-server owner link
   ```

Open the link at once and send it to nobody: whoever opens it first is the owner. No certificate yet? Wait a minute and open it again.

**Next: [the guide](https://docs.cmdop.ai/guides/self-hosted).** It adds your computers and agents, brings a backup back, and says what does not work yet, such as the phone apps.

### A container as one of its computers

On another machine than the server's, with your own name in the last line:

```sh
docker run -d --name cmdop --hostname my-container --restart unless-stopped \
  -e CMDOP_RESTARTED_BY_CONTAINER=1 -v cmdop-home:/home/cmdop ghcr.io/commandoperator/cmdop
docker exec -it cmdop cmdop setup --server wss://cmdop.example.com/ws/machine
```

Then let it in on your server's page, under **Computers**. Do not type your email into that container: the email signs in to CMDOP's own server, not to yours.

## Keep it safe

- **Whoever controls this server controls your computers.** Do not let agents run commands on its machine.
- **It updates itself** ([below](#update)). To hear of each version, choose **Watch**, **Custom**, **Releases** on this page.
- **Keep a backup on another machine.** The copy that the server makes before an update lies beside its data. This makes one, also while the server runs. Keep it secret:

  ```sh
  docker compose exec -T server cmdop-server backup - > copy.db
  ```

- `docker compose down -v` deletes everything that the server knows.

## Update

From 0.1.83 on the server takes new versions by itself, also in Docker. It checks CMDOP's signature, copies the data, tries the new version and goes back if that
does not work. A version waits for some days and for a quiet hour; one that closes a security hole comes as soon as nobody is working. Expect a short break.

```sh
docker compose exec server cmdop-server status
```

This says which version runs and whether an update waits or went back.

To switch it off, add this to `server.toml` and run `docker compose restart`. Security releases do not come by themselves then either:

```toml
[updates]
automatic = false
```

**An older version than 0.1.83**, or by hand: make a backup, then, in this folder:

```sh
git pull
docker compose pull
docker compose up -d
```

`git pull` keeps your `server.toml`. The version in `compose.yaml` is the one that a new server begins with; a newer one that the server took by itself stays.
The tag `latest` is always the version that CMDOP offers now.

---

[Ask a question](https://cmdop.ai/contact) · [Report a security problem](SECURITY.md) · [What changed](https://docs.cmdop.ai/help/changelog) ·
[Without Docker](https://docs.cmdop.ai/guides/self-hosted)
