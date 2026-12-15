# SPDX-License-Identifier: GPL-2.0-only
# KRILIKD exec gate as an external module (docs/EXEC_GATE_LKM.md):
#   make -C .github/kernel-src/krilikd_exec_gate_lkm KDIR=<GKI DDK kdir> LLVM=1 ARCH=arm64
# The module is krilikd_exec_gate.ko; its source includes ../krilikd_exec_gate/.
ifneq ($(KERNELRELEASE),)
obj-m := krilikd_exec_gate.o
krilikd_exec_gate-y := krilikd_exec_gate_lkm.o
else
KDIR ?= /lib/modules/$(shell uname -r)/build

.PHONY: modules clean
modules clean:
	$(MAKE) -C $(KDIR) M=$(CURDIR) $@
endif
