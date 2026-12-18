import org.junit.Test;
import static org.junit.Assert.*;

public class PhoneValidatorTest {

    // 有效等价类测试用例

    // 3位数，首位为1（如110等）
    @Test
    public void testValid3DigitsStartingWith1() {
        assertTrue("110 should be valid", PhoneValidator.isValidPhoneNumber("110"));
        assertTrue("119 should be valid", PhoneValidator.isValidPhoneNumber("119"));
        assertTrue("122 should be valid", PhoneValidator.isValidPhoneNumber("122"));
    }

    // 8位数，首位不为0（本地座机号码）
    @Test
    public void testValid8DigitsNotStartingWith0() {
        assertTrue("12345678 should be valid", PhoneValidator.isValidPhoneNumber("12345678"));
        assertTrue("23456789 should be valid", PhoneValidator.isValidPhoneNumber("23456789"));
        assertTrue("98765432 should be valid", PhoneValidator.isValidPhoneNumber("98765432"));
    }

    // 11位数，首位为1（手机号码）
    @Test
    public void testValid11DigitsStartingWith1() {
        assertTrue("13812345678 should be valid", PhoneValidator.isValidPhoneNumber("13812345678"));
        assertTrue("15987654321 should be valid", PhoneValidator.isValidPhoneNumber("15987654321"));
        assertTrue("18888888888 should be valid", PhoneValidator.isValidPhoneNumber("18888888888"));
    }

    // 11位数，首位为0（北京等地座机号码）
    @Test
    public void testValid11DigitsStartingWith0() {
        assertTrue("01012345678 should be valid", PhoneValidator.isValidPhoneNumber("01012345678"));
        assertTrue("02187654321 should be valid", PhoneValidator.isValidPhoneNumber("02187654321"));
    }

    // 12位数，首位为0（杭州等地座机号码）
    @Test
    public void testValid12DigitsStartingWith0() {
        assertTrue("010112345678 should be valid", PhoneValidator.isValidPhoneNumber("010112345678"));
        assertTrue("021187654321 should be valid", PhoneValidator.isValidPhoneNumber("021187654321"));
        assertTrue("057112345678 should be valid", PhoneValidator.isValidPhoneNumber("057112345678"));
    }

    // 边界情况和格式测试
    @Test
    public void testValidWithSeparators() {
        assertTrue("138-1234-5678 should be valid", PhoneValidator.isValidPhoneNumber("138-1234-5678"));
        assertTrue("010-12345678 should be valid", PhoneValidator.isValidPhoneNumber("010-12345678"));
        assertTrue("(138)1234-5678 should be valid", PhoneValidator.isValidPhoneNumber("(138)1234-5678"));
        assertTrue("138 1234 5678 should be valid", PhoneValidator.isValidPhoneNumber("138 1234 5678"));
    }

    // 无效等价类测试用例

    // 非数字字符测试
    @Test
    public void testInvalidNonNumericCharacters() {
        assertFalse("abc should be invalid", PhoneValidator.isValidPhoneNumber("abc"));
        assertFalse("12a34 should be invalid", PhoneValidator.isValidPhoneNumber("12a34"));
        assertFalse("12#34 should be invalid", PhoneValidator.isValidPhoneNumber("12#34"));
    }

    // 3位数但首位不为1
    @Test
    public void testInvalid3DigitsNotStartingWith1() {
        assertFalse("210 should be invalid", PhoneValidator.isValidPhoneNumber("210"));
        assertFalse("010 should be invalid", PhoneValidator.isValidPhoneNumber("010"));
        assertFalse("355 should be invalid", PhoneValidator.isValidPhoneNumber("355"));
    }

    // 8位数但首位为0
    @Test
    public void testInvalid8DigitsStartingWith0() {
        assertFalse("01234567 should be invalid", PhoneValidator.isValidPhoneNumber("01234567"));
        assertFalse("02345678 should be invalid", PhoneValidator.isValidPhoneNumber("02345678"));
    }

    // 11位数但首位不是1或0
    @Test
    public void testInvalid11DigitsNotStartingWith1Or0() {
        assertFalse("21234567890 should be invalid", PhoneValidator.isValidPhoneNumber("21234567890"));
        assertFalse("31234567890 should be invalid", PhoneValidator.isValidPhoneNumber("31234567890"));
        assertFalse("91234567890 should be invalid", PhoneValidator.isValidPhoneNumber("91234567890"));
    }

    // 12位数但首位不为0
    @Test
    public void testInvalid12DigitsNotStartingWith0() {
        assertFalse("110112345678 should be invalid", PhoneValidator.isValidPhoneNumber("110112345678"));
        assertFalse("221187654321 should be invalid", PhoneValidator.isValidPhoneNumber("221187654321"));
    }

    // 其他位数（非3、8、11、12位数）
    @Test
    public void testInvalidOtherLengths() {
        // 1位数
        assertFalse("1 should be invalid", PhoneValidator.isValidPhoneNumber("1"));
        // 2位数
        assertFalse("12 should be invalid", PhoneValidator.isValidPhoneNumber("12"));
        // 4位数
        assertFalse("1234 should be invalid", PhoneValidator.isValidPhoneNumber("1234"));
        // 5位数
        assertFalse("12345 should be invalid", PhoneValidator.isValidPhoneNumber("12345"));
        // 6位数
        assertFalse("123456 should be invalid", PhoneValidator.isValidPhoneNumber("123456"));
        // 7位数
        assertFalse("1234567 should be invalid", PhoneValidator.isValidPhoneNumber("1234567"));
        // 9位数
        assertFalse("123456789 should be invalid", PhoneValidator.isValidPhoneNumber("123456789"));
        // 10位数
        assertFalse("1234567890 should be invalid", PhoneValidator.isValidPhoneNumber("1234567890"));
        // 13位数
        assertFalse("1234567890123 should be invalid", PhoneValidator.isValidPhoneNumber("1234567890123"));
    }

    // 空字符串和null测试
    @Test
    public void testInvalidNullOrEmpty() {
        assertFalse("null should be invalid", PhoneValidator.isValidPhoneNumber(null));
        assertFalse("empty string should be invalid", PhoneValidator.isValidPhoneNumber(""));
    }

    // 包含特殊字符的测试
    @Test
    public void testValidWithSpecialCharsInRightFormat() {
        // 这些测试验证方法能正确提取数字
        assertTrue("138-1234-5678 should be valid", PhoneValidator.isValidPhoneNumber("138-1234-5678"));
        assertTrue("138.1234.5678 should be valid", PhoneValidator.isValidPhoneNumber("138.1234.5678"));
        assertTrue("138 1234 5678 should be valid", PhoneValidator.isValidPhoneNumber("138 1234 5678"));
        assertTrue("(010)1234-5678 should be valid", PhoneValidator.isValidPhoneNumber("(010)1234-5678"));
    }
}
