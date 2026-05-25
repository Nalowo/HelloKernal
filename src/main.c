#define pr_fmt(fmt) KBUILD_MODNAME ": " fmt

#include <linux/init.h>
#include <linux/kernel.h>
#include <linux/module.h>
#include <linux/moduleparam.h>
#include <linux/mutex.h>
#include <linux/string.h>

#define TARGET_LEN 13

static int INDEX = -1;
static int CHVALUE = (int)'\0';
static char STR[TARGET_LEN + 1] = "_____________\0";

static int SetIndexValue(const char *val, const struct kernel_param *kp) {
  int idx;
  int ret = kstrtoint(val, 10, &idx);
  if (ret) {
    pr_err("kstrtoint error\n");
    return ret;
  }

  if (idx < 0 || idx >= TARGET_LEN) {
    pr_err("wrong idx value\n");
    return -1;
  }

  INDEX = idx;
  return 0;
}

static int GetIndexValue(char *buffer, const struct kernel_param *kp) {
  return sprintf(buffer, "%d\n", INDEX);
}

static int SetCharValue(const char *val, const struct kernel_param *kp) {
  int ch = (int)'\0';

  int ret = kstrtoint(val, 0, &ch);
  if (ret) {
    pr_err("kstrtoint error\n");
    return ret;
  }

  if (ch < 0x20 || ch > 0x7e) {
    pr_err("wrong char value\n");
    return -1;
  }

  int idx = INDEX;
  if (idx < 0 || idx >= TARGET_LEN) {
    pr_err("wrong index value\n");
    return -1;
  }

  STR[idx] = (char)ch;
  CHVALUE = ch;
  return 0;
}

static int GetCharValue(char *buffer, const struct kernel_param *kp) {
  int ch = CHVALUE;
  return scnprintf(buffer, PAGE_SIZE, "%d\n", ch);
}

static int GetStr(char *buffer, const struct kernel_param *kp) {
  int len = scnprintf(buffer, PAGE_SIZE, "%s\n", STR);
  return len;
}

static int SetStr(const char *val, const struct kernel_param *kp) { return -1; }

static const struct kernel_param_ops indexParams = {
    .set = SetIndexValue,
    .get = GetIndexValue,
};

static const struct kernel_param_ops charParams = {
    .set = SetCharValue,
    .get = GetCharValue,
};

static const struct kernel_param_ops strParams = {
    .set = SetStr,
    .get = GetStr,
};

module_param_cb(INDEX, &indexParams, &INDEX, 0664);
MODULE_PARM_DESC(INDEX, "Position index to set char value");

module_param_cb(CHVALUE, &charParams, &CHVALUE, 0644);
MODULE_PARM_DESC(CHVALUE, "Character value");

module_param_cb(STR, &strParams, &STR, 0444);
MODULE_PARM_DESC(STR, "String value");

static int __init hello_init(void) {
  pr_info("init\n");
  return 0;
}

static void __exit hello_exit(void) { pr_info("exit\n"); }

module_init(hello_init);
module_exit(hello_exit);

MODULE_LICENSE("GPL");
MODULE_AUTHOR("UserName");
MODULE_DESCRIPTION("HelloModule");
MODULE_VERSION("1.0");