#!/bin/sh
set -eu

ARTIFACTORY_URL=${ARTIFACTORY_URL:?}
ADMIN_PASSWORD=${ADMIN_PASSWORD:?}
READER_PASSWORD=${READER_PASSWORD:?}

wait_for_auth() {
  user=$1
  password=$2
  attempts=${3:-240}
  while [ "$attempts" -gt 0 ]; do
    if curl -fsS -u "${user}:${password}" \
      "${ARTIFACTORY_URL}/artifactory/api/system/version" >/dev/null 2>&1
    then
      return 0
    fi
    attempts=$((attempts - 1))
    sleep 5
  done
  return 1
}

wait_for_auth admin "$ADMIN_PASSWORD" ||
  { echo "Artifactory did not accept its bootstrapped admin credential" >&2; exit 1; }

if ! wait_for_auth reader "$READER_PASSWORD" 1; then
  reader_payload=$(jq -cn --arg password "$READER_PASSWORD" '{
    name: "reader",
    email: "reader@localhost",
    password: $password,
    retypePassword: $password,
    admin: false,
    profileUpdatable: false,
    disableUIAccess: true,
    internalPasswordDisabled: false
  }')
  if ! curl -fsS -u "admin:${ADMIN_PASSWORD}" -X POST \
    "${ARTIFACTORY_URL}/artifactory/ui/users" \
    -H 'Content-Type: application/json' \
    -H 'X-Requested-With: XMLHttpRequest' \
    --data "$reader_payload" >/dev/null
  then
    curl -fsS -u "admin:${ADMIN_PASSWORD}" -X PUT \
      "${ARTIFACTORY_URL}/artifactory/ui/users/reader" \
      -H 'Content-Type: application/json' \
      -H 'X-Requested-With: XMLHttpRequest' \
      --data "$reader_payload" >/dev/null
  fi
fi

wait_for_auth reader "$READER_PASSWORD" 12 ||
  { echo "provisioned CAAS reader account cannot authenticate" >&2; exit 1; }
echo "read-only CAAS registry account is ready"

python3 /bootstrap/configure-maven.py
