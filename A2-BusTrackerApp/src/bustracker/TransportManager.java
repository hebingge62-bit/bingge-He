package bustracker;

class TransportManager {
    private final Assignable vehicle;

    public TransportManager(Assignable vehicle) {
        this.vehicle = vehicle;
    }

    public void allocate(String driverName) {
        vehicle.assignDriver(driverName);
    }
}