// SPDX-License-Identifier: GPL-2.0-only
/*
 * Protocol-1 command handling of the KRILIKD exec gate as first shipped (53e076f4, before the
 * "version" command), kept verbatim for tests/test_krilikd_exec_gate.py: kernels built from
 * it are on phones, so a new KriZygisk client is tested against this code, not a guess of it.
 */

static int kxg_command(const char *cmd)
{
	int ret = 0;

	if (!strcmp(cmd, "arm")) {
		spin_lock(&kxg_lock);
		if (kxg_safemode)
			ret = -EPERM;
		else
			kxg_armed = true;
		spin_unlock(&kxg_lock);
	} else if (!strcmp(cmd, "disarm")) {
		spin_lock(&kxg_lock);
		kxg_armed = false;
		spin_unlock(&kxg_lock);
	} else if (!strcmp(cmd, "clear")) {
		spin_lock(&kxg_lock);
		kxg_nwatch = 0;
		memset(kxg_watch, 0, sizeof(kxg_watch));
		spin_unlock(&kxg_lock);
	} else if (!strcmp(cmd, "status")) {
		spin_lock(&kxg_lock);
		kxg_status_pending = true;
		spin_unlock(&kxg_lock);
		wake_up_interruptible(&kxg_read_wq);
	} else if (!strncmp(cmd, "watch ", 6)) {
		ret = kxg_cmd_watch(cmd + 6);
	} else if (!strncmp(cmd, "release ", 8)) {
		ret = kxg_cmd_release(cmd + 8);
	} else {
		ret = -EINVAL;
	}
	return ret;
}

static ssize_t kxg_write(struct file *file, const char __user *buf,
			 size_t count, loff_t *ppos)
{
	char cmd[KXG_CMD_MAX];
	size_t len = count;
	int ret;

	if (!count)
		return 0;
	if (count >= sizeof(cmd))
		return -EINVAL;
	if (copy_from_user(cmd, buf, count))
		return -EFAULT;
	cmd[len] = '\0';
	if (cmd[len - 1] == '\n')
		cmd[--len] = '\0';
	if (strlen(cmd) != len)
		return -EINVAL;		/* embedded NUL or second line */

	if (mutex_lock_interruptible(&kxg_mutex))
		return -ERESTARTSYS;
	ret = kxg_command(cmd);
	mutex_unlock(&kxg_mutex);
	return ret ? ret : (ssize_t)count;
}
