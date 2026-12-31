# Dipakai buka.sh dan kunci.sh: mengisi KEY dari file key, atau dari password yang diketik.
# $1 = lokasi file key (boleh kosong), $2 = folder repo, $3 = folder sementara
if [ -n "$1" ]; then
    [ -f "$1" ] || { echo "File key tidak ada: $1" >&2; exit 1; }
    KEY=$(realpath "$1")
elif [ -f "$2/prdnxbe.key" ]; then
    KEY="$2/prdnxbe.key"
else
    printf 'Password: ' >&2
    stty -echo 2>/dev/null || true
    IFS= read -r pw || true
    stty echo 2>/dev/null || true
    echo >&2
    KEY="$3/key"
    printf %s "$pw" | openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -md sha256 -pass stdin \
        -in "$2/kunci_password.enc" -out "$KEY" 2>/dev/null || { echo "Password salah" >&2; exit 1; }
    unset pw
fi
