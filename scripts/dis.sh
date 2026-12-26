"$(dirname "${BASH_SOURCE[0]}")/../../rawr-x200u/.rawr-tools/uv/uv.exe" run --no-project --with pyelftools --with capstone --with numpy python -I "$(dirname "${BASH_SOURCE[0]}")/dis.py" "$@"
