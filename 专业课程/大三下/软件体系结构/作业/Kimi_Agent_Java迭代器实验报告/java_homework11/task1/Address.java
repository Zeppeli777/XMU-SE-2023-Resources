/**
 * Address: 地址类（用于演示浅克隆和深克隆的区别）
 * 包含引用类型字段，用于展示浅克隆和深克隆的不同行为
 */
public class Address implements Cloneable {
    private String city;
    private String street;

    public Address(String city, String street) {
        this.city = city;
        this.street = street;
    }

    public String getCity() { return city; }
    public void setCity(String city) { this.city = city; }
    public String getStreet() { return street; }
    public void setStreet(String street) { this.street = street; }

    @Override
    public String toString() {
        return "Address{city='" + city + "', street='" + street + "'}";
    }

    /**
     * 深克隆辅助方法
     */
    @Override
    public Address clone() {
        try {
            return (Address) super.clone();
        } catch (CloneNotSupportedException e) {
            throw new AssertionError();
        }
    }
}
