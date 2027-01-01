// SPDX-License-Identifier: GPL-2.0-only
/*
 * krilikd_arb.c - state of the anti-rollback (ARB) fuse guard
 *
 * OnePlus adds qcom_scm_update_rollback_version() to qcom-scm.ko. It asks
 * TrustZone to store the running firmware's rollback version in the SoC fuses
 * (SIP call, service QCOM_SCM_SVC_BOOT 0x01, command 0x1E, no arguments).
 * Fuses cannot be cleared: older firmware then no longer boots.
 *
 * The vendor module makes that call through __arm_smccc_smc(), which lives in
 * the kernel image. krilikd_arb_apply.py adds a check at its entry: this one
 * function ID is answered with success and never reaches TrustZone. Every other
 * call takes the original path. The vendor module stays stock.
 *
 * This guards the running system only. It cannot undo a blown fuse and does
 * not cover a boot loader that updates the fuses itself.
 *
 * Boot parameter krilikd_arb=0 lets the call through again. The state is read
 * from /sys/kernel/krilikd/caps: arb=on|off, arb_blocked=<calls answered here>.
 *
 * No EXPORT_SYMBOL: the GKI KMI and its symbol CRCs are untouched.
 */

#include <linux/atomic.h>
#include <linux/cache.h>
#include <linux/init.h>
#include <linux/types.h>

/* Both are read by arch/arm64/kernel/smccc-call.S as 32-bit words. */
extern int krilikd_arb_on;
extern atomic_t krilikd_arb_blocked;

int krilikd_arb_on __read_mostly = 1;
atomic_t krilikd_arb_blocked = ATOMIC_INIT(0);

static int __init krilikd_arb_setup(char *str)
{
	krilikd_arb_on = !(str && str[0] == '0');
	return 1;
}
__setup("krilikd_arb=", krilikd_arb_setup);
