cd "$(dirname "$0")/../.."; rawr-app/.rawr-tools/uv/uv.exe run --no-project --with pyelftools --with capstone --with numpy python -I x200u-camera-mod/scripts/dis.py "$@" </dev/null
