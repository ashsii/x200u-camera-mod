#!/usr/bin/env python3
"""LOG video on the front camera.

vivo's LOG pipeline takes the RAW frame of the sensor and applies the LOG curve to it. The driver builds
the link for that frame only if the camera runs in a DCG mode, and it takes the frame from the port
PreviewRAW, which exists only in the pipeline for two exposures. The front sensor has neither: with LOG
on, the pipeline has no input and the camera service crashes. Three changes, all only for camera 1 (front)
in a LOG session (ExtensionModule::m_enableDCG14bitOfflinePreview):

1. com.qti.chi.override.so, ExtensionModule::SetDeviceHDRDCGMode: report DCG mode 3 with 14 bits, so that
   the driver uses the link. The code replaces the log line "DCG mode condition not satisfied".
   ExtensionModule::InitializeOverrideSession: vivo sets m_enableDCG14bitOfflinePreview in a LOG session and
   does not clear it in the next session without LOG. On the front camera all the changes here then stayed on
   in Pro photo and the camera service crashed (tombstone_04, 2026-12-27). Now it is cleared for camera 1.
2. com.qti.feature2.gs.sm8750.so
   ChiFeature2GraphSelector::PruneInternalGraphLinks: the link starts at the port RAW (3), where the front
   camera delivers its frame, not at PreviewRAW (43). It is used in every request with normal
   post-processing (rule 7). The other links of that rule into the post-processing step (picture, small
   pictures, second RAW input) are not used; the metadata link is.
   GetTuningFeature2Mode: choose the image tuning for LOG (118, or 172 for the normal-looking preview)
   although the camera does not run in the mode with two exposures.
3. com.qti.feature2.rtpostproc.sm8750.so, OnPopulateConfigurationSettings: feature 1 = 2 for the image
   tuning, as for the rear cameras in LOG. Together with the second change in 2 the driver then uses the
   LOG set that fronttune_patcher.py adds to the front camera's tuning file.
4. com.qti.feature2.rtmcx.sm8750.so, ChiFeature2RealTimeMCX::OnConfigureOutputPorts: the port RAW delivers
   16-bit words with 14 bits, as PreviewRAW does for the rear cameras (format 0x144), not packed 10 bits.
   This keeps the input of the LOG pipeline the same for all cameras; it does not change the brightness.

usage: uv run --with keystone-engine python driver/frontlog_patcher.py override|gs|rtpp|rtmcx <in> <out>
Input: the outputs of hal_patcher.py (override) and tune_patcher.py (gs), stock (rtpp), the file in use before (rtmcx).
"""
import hashlib, struct, sys
from keystone import Ks, KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN

NOP = bytes.fromhex('1f2003d5')
asm = lambda code, at: bytes(Ks(KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN).asm(code, at)[0])

def override(b):
    start, end = 0x402B30, 0x402BF0                         # the log line; the store of mode 0 follows at end
    expect(b, end, '7f120079')                              # strh wzr, [x19, #8]
    expect(b, 0x402A7C, 'ca0250b9')                         # ldr w10, [x22, #0x1000]: x22 = module + 0x8b88
    code = asm('''
        ldr w8, [x19]               // physical camera
        cmp w8, #1
        b.ne #0x402bf0
        ldr w8, [x22, #0x1004]      // m_enableDCG14bitOfflinePreview
        cmp w8, #1
        b.ne #0x402bf0
        mov w8, #0xe03              // mode 3, 14 bits
        strh w8, [x19, #8]
        b #0x402bf4''', start)
    site, back = 0x3D9804, start + len(code)                # every session without LOG comes through site
    expect(b, site, '6c434039')                             # ldrb w12, [x27, #0x10]
    expect(b, 0x3D9B9C, '80e70cb9')                         # str w0, [x28, #0xce4]: LOG sets the flag here
    code += asm('''
        ldr w12, [sp, #0x13c]       // logical camera
        cmp w12, #1
        b.ne out
        str wzr, [x28, #0xce4]      // m_enableDCG14bitOfflinePreview
    out:
        ldrb w12, [x27, #0x10]
        b #0x3d9808''', back)
    b[site:site + 4] = asm(f'b #{back}', site)
    assert len(code) <= end - start
    b[start:end] = code + NOP * ((end - start - len(code)) // 4)

def gs(b):
    site = 0x91568                                          # the record of a link is on the stack, nothing decided yet
    expect(b, site, '7f4b0071')                             # cmp w27, #0x12
    add(b, site, '''
        bl #0x156ef0                // ExtensionModule::GetInstance
        mov w8, #0x9b8c
        ldr w8, [x0, x8]            // m_enableDCG14bitOfflinePreview
        cmp w8, #1
        b.ne out
        ldr x9, [x24, #8]
        ldr w9, [x9, #0x184]        // logical camera
        cmp w9, #1
        b.ne out
        ldr w8, [sp, #0x190]        // link goes to: 38 = RealtimePostProcessor
        cmp w8, #38
        b.ne out
        ldr x10, [sp, #0x1d8]       // rules of the link (logical, physical camera)
        ldr x11, [sp, #0x1f8]
        ldrb w8, [sp, #0x182]       // from port
        cmp w8, #43
        b.eq raw
        ldrb w9, [sp, #0x1c2]       // to port 13 = META_IN
        cmp w9, #13
        b.eq out
        cmp w8, #3                  // RAW to FULL_IN (0): the redirected link, seen again in a request
        ccmp w9, #0, #0, eq
        b.eq out
        and x10, x10, #0xffffffffffffff7f
        and x11, x11, #0xffffffffffffff7f
        b store
    raw:
        mov w8, #3
        strb w8, [sp, #0x182]
        orr x10, x10, #0x80
        orr x11, x11, #0x80
    store:
        str x10, [sp, #0x1d8]
        str x11, [sp, #0x1f8]
    out:
        cmp w27, #0x12
        b #0x9156c''')
    site = 0x134c24                                         # w14 = HDRFeatureMode of the request; only called by FillTuningModeData
    expect(b, site, 'df010071')                             # cmp w14, #0
    add(b, site, '''
        cbnz w14, out
        ldr x9, [x29]               // frame of FillTuningModeData
        ldur w9, [x9, #-0x24]       // feature 1
        cmp w9, #2
        b.ne out
        bl #0x156ef0                // ExtensionModule::GetInstance
        mov w8, #0x9b8c
        ldr w8, [x0, x8]            // m_enableDCG14bitOfflinePreview
        cmp w8, #1
        cset w14, eq
        mov w27, #0x33
    out:
        cmp w14, #0
        b #0x134c28''')

def rtpp(b):
    site = 0x341d0                                          # feature 1 is decided: [sp, #0xa4]
    expect(b, site, 'af6a46b9')                             # ldr w15, [x21, #0x668]
    add(b, site, '''
        ldr x9, [x21, #0x200]
        ldr w9, [x9, #0x184]        // logical camera
        cmp w9, #1
        b.ne out
        bl #0x789c0                 // ExtensionModule::GetInstance
        mov w8, #0x9b8c
        ldr w8, [x0, x8]            // m_enableDCG14bitOfflinePreview
        cmp w8, #1
        b.ne out
        mov w8, #2
        str w8, [sp, #0xa4]
    out:
        ldr w15, [x21, #0x668]
        b #0x341d4''')

def rtmcx(b):
    site = 0x7ea80                                          # w0 = DCG mode, w25 = HDR mode, w26 = port, x19 = logical camera
    expect(b, site, '3f0700f1')                             # cmp x25, #1
    add(b, site, '''
        cmp x25, #1
        b.eq #0x7ea88
        and w10, w0, #0xfffffffe
        cmp w10, #2
        b.ne #0x7eae4
        ldr w10, [x19, #0x184]
        cmp w10, #1
        b.ne #0x7eae4
        cmp w26, #3
        b.ne #0x7eae4
        b #0x7ea9c''')

def add(b, site, src):
    """put the code after the last byte of the program segment and jump to it from site"""
    ph, n = struct.unpack_from('<Q', b, 32)[0], struct.unpack_from('<H', b, 56)[0]
    i, x = next((ph + i*56, s) for i in range(n) for s in [struct.unpack_from('<IIQQQQQ', b, ph + i*56)] if s[0] == 1 and s[1] & 1)
    assert x[2] == x[3] and x[5] == x[6]
    at = x[2] + x[5] + 15 & ~15
    code = asm(src, at)
    assert not any(b[at:at + len(code)]) and at + len(code) <= x[2] + x[5] + 0xFFF & ~0xFFF, 'no room'
    b[at:at + len(code)] = code
    b[site:site + 4] = asm(f'b #{at}', site)
    end = at + len(code) - x[2]
    struct.pack_into('<QQ', b, i + 32, end, end)

def expect(b, at, h):
    if b[at:at + 4].hex() != h: sys.exit(f'{at:#x}: {b[at:at+4].hex()}, expected {h}')

if __name__ == '__main__':
    b = bytearray(open(sys.argv[2], 'rb').read())
    {'override': override, 'gs': gs, 'rtpp': rtpp, 'rtmcx': rtmcx}[sys.argv[1]](b)
    open(sys.argv[3], 'wb').write(b)
    print(sys.argv[3], hashlib.sha256(b).hexdigest()[:16])
