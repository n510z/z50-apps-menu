# SPDX-License-Identifier: GPL-3.0-or-later
"""Call helpers from z50-qemu-emulator/tools/z50_native.py. The test supplies its own Unicorn machine."""
import struct
from unicorn.arm_const import *

RAM, STACK, STOP = 0x50000000, 0x60000000, 0x600ff000
SAVED = (UC_ARM_REG_R4, UC_ARM_REG_R5, UC_ARM_REG_R6, UC_ARM_REG_R7,
         UC_ARM_REG_R8, UC_ARM_REG_R9, UC_ARM_REG_R10, UC_ARM_REG_R11)

class Context:
    def map(self, address, size):
        for page in range(address&~4095, (address+size+4095)&~4095, 4096):
            if page not in self.pages:
                self.u.mem_map(page,4096)
                self.pages.add(page)

    def write(self, address, data):
        self.u.mem_write(address, bytes(data))

    def word(self, address, value):
        self.write(address, struct.pack('<I',value))

    def read_word(self, address):
        return struct.unpack('<I',self.u.mem_read(address,4))[0]

    def call(self, address, args=(), limit=1000000):
        u=self.u
        saved=[0x11223300+i for i in range(8)]
        for r,v in zip(SAVED,saved): u.reg_write(r,v)
        for r,v in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3),args):
            u.reg_write(r,v)
        u.reg_write(UC_ARM_REG_SP,STACK+0xf0000)
        for i,value in enumerate(args[4:]): self.word(STACK+0xf0000+4*i,value)
        u.reg_write(UC_ARM_REG_LR,STOP|1)
        u.emu_start(address|1,STOP,timeout=3000000,count=limit)
        assert u.reg_read(UC_ARM_REG_PC)==STOP, f'No return: {u.reg_read(UC_ARM_REG_PC):#x}'
        assert u.reg_read(UC_ARM_REG_SP)==STACK+0xf0000,'Stack corrupted'
        assert [u.reg_read(r) for r in SAVED]==saved,'Preserved register corrupted'
        return u.reg_read(UC_ARM_REG_R0)
