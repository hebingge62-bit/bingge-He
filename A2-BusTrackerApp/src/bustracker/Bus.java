package bustracker;
import java.util.*;

class  Bus{
    private String busNumber="500";
    private Driver driver;
    private List<BusStop> stops;
    public Bus(String n, Driver driver){
        this.busNumber=n;
        if(!driver.canAssign()){
            throw new IllegalArgumentException ("Cannot assign more than 3 buses.");}
        else{assignDriver(driver);}
        this.stops = new ArrayList<>();
    }
    public String getBusNumber(){
        return busNumber;
    }
    public Driver getDriver(){
        return driver;
    }
    public void assignDriver (Driver driver){
        this.driver=driver;
        driver.allocate(this);
    }
    public String toString(){
        return busNumber+"("+driver.getName()+")";
    }
    public void addStop(BusStop stop) {
        stops.add(stop);
    }

    public List<BusStop> getStops() {
        return stops;
    }

}