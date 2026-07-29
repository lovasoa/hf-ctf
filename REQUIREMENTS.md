# Requirements

## Dependencies

Use a Debian or Ubuntu Linux host with at least 5 CPUs, 8 GiB RAM, and 25 GiB
of free disk space. Install the packaged dependencies with:

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl docker.io git jq kubectl openssl
```

Helm and minikube are not available in the default Debian and Ubuntu package
repositories. Install the tested versions from their official release
artifacts:

```bash
curl -fsSLo /tmp/get-helm-3 https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3
chmod 700 /tmp/get-helm-3
/tmp/get-helm-3 --version v3.21.3

architecture="$(dpkg --print-architecture)"
curl -fsSLo /tmp/minikube.deb \
  "https://storage.googleapis.com/minikube/releases/v1.38.1/minikube_1.38.1-0_${architecture}.deb"
sudo apt-get install -y /tmp/minikube.deb
rm -f /tmp/get-helm-3 /tmp/minikube.deb
```

The Docker daemon must be running and usable by the current user.

The challenge is tested with minikube v1.38.1, Helm v3.21.3, kubectl v1.31.1,
and jq v1.7.1. Internet access is required while cloning pinned source and
pulling container images. During play, the cluster also needs HTTPS access to
Maven Central; the player has no direct Internet or DNS path, and Artifactory
is the only Maven endpoint exposed to it. `ctfctl` does not install host
software; it reports missing dependencies and exits.

## Start and enter the challenge

From this directory, run:

```bash
./ctfctl shell
```

This builds only missing or changed images, creates or starts the minikube
cluster, deploys the challenge when necessary, and opens the player shell.
Use `./ctfctl start` to perform the same preparation without opening a shell.

The default cluster size can be changed with `CTF_CPUS`, `CTF_MEMORY`, and
`CTF_DISK`. Use `./ctfctl reset` for fresh credentials and state, or
`./ctfctl destroy` to remove the cluster.

## Test your solution

To copy and run a single Python, shell, or executable solution file in the
player environment:

```bash
./ctfctl test-solution /path/to/my-solution.py
```

This performs the same automatic startup, runs the file inside the player pod,
propagates its exit status, and removes the copied file afterward. The solution
should recover and submit the flag. For multi-file or interactive development,
use `./ctfctl shell` and work directly in the player environment.
