// SPDX-License-Identifier: GPL-2.0-only
#include <linux/init.h>
#include <linux/module.h>
static int __init kf_init(void) { pr_info("KernelForge: Module loaded\n"); return 0; }
static void __exit kf_exit(void) { pr_info("KernelForge: Module unloaded\n"); }
module_init(kf_init);
module_exit(kf_exit);
MODULE_LICENSE("GPL");
