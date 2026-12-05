import struct

OMEGA_FLAG = 0x8000000000000000
MACRO_M504 = 504

class GaudiProcessor:
    """Точная эмуляция 64-байтного L1-регистра gaudi_state (core/gaudi_x86_64.asm)."""

    @staticmethod
    def gaudi_op_i(rdi: int, rsi: int) -> int:
        # Branchless !i choice-cancellation gate: xor + cmovz при (rdi + rsi) == 0
        mask64 = 0xFFFFFFFFFFFFFFFF
        rdi &= mask64
        rsi &= mask64
        rax = rdi ^ rsi
        rdx = (rdi + rsi) & mask64
        return 0 if rdx == 0 else rax

    @classmethod
    def step_m504(cls, tick: int, weight: int, mobius_twist: int) -> dict:
        t = ((tick - 1) % MACRO_M504) + 1
        phase_z7 = t % 7
        omega_cnt = t // 7                 # 72 сброса Z7 за макроцикл 504
        scale_idx = omega_cnt
        k21_acc = t % 21                   # Staccato (mod 21)
        k24_acc = t % 24                   # Legato (mod 24)
        sector_168 = (t - 1) // 168        # G_168 = PSL(2,7) сектор (0..2)

        # Вычисление F_{n-1} и F_n на шаге scale_idx (по модулю 2^64)
        f_prev, f_curr = 0, 1
        for _ in range(scale_idx):
            f_prev, f_curr = f_curr, (f_prev + f_curr) & 0xFFFFFFFFFFFFFFFF

        # Вентиль !i объединяет вес кворума и перекрут Мёбиуса с флагом OMEGA_FLAG
        op_res = cls.gaudi_op_i(weight, -mobius_twist if mobius_twist else 0)
        inv_flags = (OMEGA_FLAG | op_res) if phase_z7 == 0 else op_res

        cache_line = struct.pack('<8Q', scale_idx, phase_z7, f_prev, f_curr, k21_acc, k24_acc, omega_cnt, inv_flags)
        return {
            'macro_tick': t,
            'sector_168': sector_168,
            'phase_z7': phase_z7,
            'phase_21': k21_acc,
            'phase_24': k24_acc,
            'omega_cnt': omega_cnt,
            'f_curr': f_curr,
            'invariant_hex': f"0x{inv_flags:016x}",
            'cache_line_hex': cache_line.hex()
        }
