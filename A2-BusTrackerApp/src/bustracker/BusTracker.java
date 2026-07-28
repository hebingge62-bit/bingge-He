package bustracker;
import java.util.*;
//Observable bus tracker
public class BusTracker extends Observable {
    private final Bus bus;

    public BusTracker(Bus bus) {
        this.bus = bus;
    }

    public Bus getBus() {
        return bus;
    }

    public void notifyArrival(BusStop stop, int etaMinutes) {
        String msg = bus.getBusNumber() + " arriving at " + stop.toString() + " in " + etaMinutes + " mins";
        setChanged();
        notifyObservers(msg);
    }

}
