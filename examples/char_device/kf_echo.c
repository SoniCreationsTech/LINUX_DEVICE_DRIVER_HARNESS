// SPDX-License-Identifier: GPL-2.0-only
/* Per-open bounded echo buffer. No hardware access or privileged commands. */
#include <linux/fs.h>
#include <linux/miscdevice.h>
#include <linux/module.h>
#include <linux/mutex.h>
#include <linux/slab.h>
#include <linux/uaccess.h>

#define KF_CAPACITY 256
struct kf_buffer {
	struct mutex lock;
	size_t len;
	loff_t cursor;
	char data[KF_CAPACITY];
};

static int kf_open(struct inode *inode, struct file *file)
{
	struct kf_buffer *buf = kzalloc(sizeof(*buf), GFP_KERNEL);

	if (!buf)
		return -ENOMEM;
	mutex_init(&buf->lock);
	file->private_data = buf;
	return stream_open(inode, file);
}

static int kf_release(struct inode *inode, struct file *file)
{
	kfree(file->private_data);
	return 0;
}

static ssize_t kf_read(struct file *file, char __user *out, size_t count,
		       loff_t *pos)
{
	struct kf_buffer *buf = file->private_data;
	ssize_t ret;

	if (mutex_lock_interruptible(&buf->lock))
		return -ERESTARTSYS;
	ret = simple_read_from_buffer(out, count, &buf->cursor, buf->data, buf->len);
	mutex_unlock(&buf->lock);
	return ret;
}

static ssize_t kf_write(struct file *file, const char __user *in,
			size_t count, loff_t *pos)
{
	struct kf_buffer *buf = file->private_data;
	char tmp[KF_CAPACITY];

	if (!count)
		return 0;
	if (count > sizeof(tmp))
		return -EMSGSIZE;
	if (copy_from_user(tmp, in, count))
		return -EFAULT;
	if (mutex_lock_interruptible(&buf->lock))
		return -ERESTARTSYS;
	memcpy(buf->data, tmp, count);
	buf->len = count;
	buf->cursor = 0;
	mutex_unlock(&buf->lock);
	return count;
}

static const struct file_operations kf_fops = {
	.owner = THIS_MODULE,
	.open = kf_open,
	.release = kf_release,
	.read = kf_read,
	.write = kf_write,
};

static struct miscdevice kf_dev = {
	.minor = MISC_DYNAMIC_MINOR,
	.name = "kf_echo",
	.fops = &kf_fops,
	.mode = 0600,
};

module_misc_device(kf_dev);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("KernelForge bounded per-open echo example");
