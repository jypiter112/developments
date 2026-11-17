interface List {
    public int getSize();
    public Object get(int index);
    public void add(Object object);
}
abstract class AbsList {
    protected  int size;
    protected  Object[] elements;

    public abstract int getSize();
    public abstract void add(Object object);

    public Object get(int index) {
        return elements[index];
    }
}

class AbsArrayList extends AbsList {
    public int getSize() {
        return elements.length;
    }

    public void add(Object object) {
        elements[size++] = object;
    }

    public void remove(int index) {
        elements[index] = null;
    }
}

class ArrayList implements List {
    private int size;
    
    private Object[] elements;
    public int getSize() {
        return elements.length;
    }
    public Object get(int index) {
        return elements[index];
    }
    public void add(Object object) {
        elements[size++] = object;
    }

    // voidaan lisätä myös toiminnallisuutta
    public void remove(int index) {

    }
}

public class Main {
    public static void main(String[] args) {
        System.out.println("Hello from null object pattern example.");
    }
}