cd "$(dirname "$0")/../.."; rawr-app/.rawr-tools/uv/uv.exe run --no-project --with numpy --with tifffile --with imagecodecs --with pillow python -I "$@" </dev/null
