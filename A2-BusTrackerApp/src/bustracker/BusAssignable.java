package bustracker;

public class BusAssignable implements Assignable {
    @Override
    public void assignDriver(String name) {
        System.out.println("Bus assigned to driver " + name);
    }
}
