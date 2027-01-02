/**
 * Student: 学生类
 * 演示浅克隆（shallow clone）和深克隆（deep clone）的区别
 */
public class Student implements Cloneable {
    private String name;
    private int age;
    private Address address;  // 引用类型字段

    public Student(String name, int age, Address address) {
        this.name = name;
        this.age = age;
        this.address = address;
    }

    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
    public int getAge() { return age; }
    public void setAge(int age) { this.age = age; }
    public Address getAddress() { return address; }
    public void setAddress(Address address) { this.address = address; }

    /**
     * 浅克隆：只复制基本类型，引用类型共享同一个对象
     */
    @Override
    public Student clone() {
        try {
            return (Student) super.clone();
        } catch (CloneNotSupportedException e) {
            throw new AssertionError();
        }
    }

    /**
     * 深克隆：递归复制所有引用类型对象
     */
    public Student deepClone() {
        try {
            Student cloned = (Student) super.clone();
            // 关键区别：对引用类型字段也进行克隆
            cloned.address = this.address.clone();
            return cloned;
        } catch (CloneNotSupportedException e) {
            throw new AssertionError();
        }
    }

    @Override
    public String toString() {
        return "Student{name='" + name + "', age=" + age + ", address=" + address + "}";
    }
}
