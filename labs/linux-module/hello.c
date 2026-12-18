#include <linux/module.h>   // 所有内核模块必须
#include <linux/kernel.h>   // printk 所需

MODULE_LICENSE("GPL");      // 声明许可证
MODULE_AUTHOR("student");
MODULE_DESCRIPTION("My first kernel module");

static int __init hello_init(void)
{
    printk(KERN_INFO "Hello, Linux Kernel!\n");
    return 0;
}

static void __exit hello_exit(void)
{
    printk(KERN_INFO "Goodbye, Linux Kernel!\n");
}

module_init(hello_init);
module_exit(hello_exit);
