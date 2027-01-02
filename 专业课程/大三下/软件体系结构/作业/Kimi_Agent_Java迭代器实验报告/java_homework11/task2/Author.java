/**
 * Author: 作者类
 * 引用类型，用于演示深克隆
 */
public class Author implements Cloneable {
    private String name;
    private String department;

    public Author(String name, String department) {
        this.name = name;
        this.department = department;
    }

    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
    public String getDepartment() { return department; }
    public void setDepartment(String department) { this.department = department; }

    @Override
    public Author clone() {
        try {
            return (Author) super.clone();
        } catch (CloneNotSupportedException e) {
            throw new AssertionError();
        }
    }

    @Override
    public String toString() {
        return "Author{name='" + name + "', dept='" + department + "'}";
    }
}
