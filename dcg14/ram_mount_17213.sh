#!/system/bin/sh
# Ephemeral RAM bind-mount tester for Vivo X200 Ultra (PD2454) — 0% partition risk.
# Usage (as root on device):
#   su -M -c "sh ram_mount_test.sh --mount <stage_vendor_lib64_dir>"
#   su -M -c "sh ram_mount_test.sh --rollback"
set -eu

TARGETS="
/vendor/lib64/com.qti.chiusecaseselector.so
/vendor/lib64/hw/com.qti.chi.override.so
/vendor/lib64/com.qti.feature2.mcreprocrt.sm8750.so
/vendor/lib64/com.qti.feature2.rtmcx.sm8750.so
/vendor/lib64/camera/com.qti.sensormodule.pd2454_imx06c.bin
/vendor/lib64/camera/com.qti.sensormodule.pd2454_imx06c_wide.bin
/vendor/lib64/camera/com.qti.sensormodule.pd2454_imx06c_wide_cnc.bin
/vendor/lib64/camera/com.qti.sensormodule.pd2454_s5khp9sp.bin
/vendor/lib64/camera/com.qti.sensormodule.pd2454_s5khp9sp_cnc.bin
"

unmount_all_layers() {
    am force-stop com.rawr.camera 2>/dev/null || true
    am force-stop com.rawr.camera.debug 2>/dev/null || true
    am force-stop com.android.camera 2>/dev/null || true
    # The camera provider keeps the HAL libraries mmap'ed, so a plain umount fails
    # with EBUSY. A lazy detach (-l) pops each stacked layer immediately; the old
    # inode is released once the daemons are restarted below.
    for target in $TARGETS; do
        guard=0
        while [ "$guard" -lt 64 ] && grep -q " $target " /proc/mounts; do
            umount -l "$target" 2>/dev/null || break
            guard=$((guard + 1))
        done
    done
}

require_global_namespace() {
    # Bind mounts must be created in the init (global) mount namespace, otherwise
    # camerahalserver never sees them. Run with: su -M -c "sh ram_mount_test.sh ..."
    if [ "$(readlink /proc/self/ns/mnt)" != "$(readlink /proc/1/ns/mnt)" ]; then
        echo "ERROR: not in the global mount namespace; re-run with 'su -M -c'" >&2
        exit 3
    fi
}

require_global_namespace

restart_camera_daemons() {
    killall -9 vendor.qti.camera.provider-service_64 vivocameraserver cameraserver 2>/dev/null || true
    sleep 11
}

case "${1:-}" in
    --rollback)
        unmount_all_layers
        rm -rf /dev/x200u_dcg14_ram
        restart_camera_daemons
        echo "ROLLBACK_OK"
        ;;
    --mount)
        SRC="${2:?Missing staged vendor/lib64 directory}"
        unmount_all_layers
        rm -rf /dev/x200u_dcg14_ram
        mkdir -p /dev/x200u_dcg14_ram/hw /dev/x200u_dcg14_ram/camera
        cp -rf "$SRC"/* /dev/x200u_dcg14_ram/
        chmod -R 0644 /dev/x200u_dcg14_ram/com.qti.chiusecaseselector.so \
                      /dev/x200u_dcg14_ram/hw/com.qti.chi.override.so \
                      /dev/x200u_dcg14_ram/camera/*.bin
        chmod 0755 /dev/x200u_dcg14_ram /dev/x200u_dcg14_ram/hw /dev/x200u_dcg14_ram/camera
        chcon -R u:object_r:vendor_file:s0 /dev/x200u_dcg14_ram
        chcon u:object_r:same_process_hal_file:s0 /dev/x200u_dcg14_ram/com.qti.chiusecaseselector.so /dev/x200u_dcg14_ram/hw/com.qti.chi.override.so

        mount --bind /dev/x200u_dcg14_ram/com.qti.chiusecaseselector.so /vendor/lib64/com.qti.chiusecaseselector.so
        mount --bind /dev/x200u_dcg14_ram/hw/com.qti.chi.override.so /vendor/lib64/hw/com.qti.chi.override.so
        for b in imx06c imx06c_wide imx06c_wide_cnc s5khp9sp s5khp9sp_cnc; do
            mount --bind "/dev/x200u_dcg14_ram/camera/com.qti.sensormodule.pd2454_${b}.bin" \
                         "/vendor/lib64/camera/com.qti.sensormodule.pd2454_${b}.bin"
        done
        restart_camera_daemons
        echo "MOUNT_OK"
        ;;
    *)
        echo "Usage: $0 [--mount <dir> | --rollback]" >&2
        exit 2
        ;;
esac
