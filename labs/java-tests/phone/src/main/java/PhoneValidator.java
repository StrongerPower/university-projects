public class PhoneValidator {

    /**
     * 验证电话号码格式是否正确
     * @param phoneNumber 待验证的电话号码字符串
     * @return 如果格式正确返回true，否则返回false
     */
    public static boolean isValidPhoneNumber(String phoneNumber) {
        // 检查是否为null或空字符串
        if (phoneNumber == null || phoneNumber.isEmpty()) {
            return false;
        }

        // 只保留数字字符
        String digitsOnly = phoneNumber.replaceAll("[^0-9]", "");

        // 检查数字长度
        int length = digitsOnly.length();

        // 根据规则验证
        switch (length) {
            case 3:
                // 首位需为1
                return digitsOnly.charAt(0) == '1';
            case 8:
                // 首位不为0
                return digitsOnly.charAt(0) != '0';
            case 11:
                // 首位需为1（手机号）或0（北京座机）
                return digitsOnly.charAt(0) == '1' || digitsOnly.charAt(0) == '0';
            case 12:
                // 首位需为0
                return digitsOnly.charAt(0) == '0';
            default:
                // 其他位数都是无效的
                return false;
        }
    }
}
