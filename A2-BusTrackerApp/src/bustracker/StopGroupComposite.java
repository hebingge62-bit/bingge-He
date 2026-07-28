package bustracker;
import java.util.*;
//Composite stop group or hub
class StopGroupComposite extends RouteComponent {
    private final List<RouteComponent> children = new ArrayList<>();

    public StopGroupComposite(String name, int dwellMinutes) {
        super(name, dwellMinutes);
    }

    public void add(RouteComponent c) {
        if (c != null) {
            children.add(c);
        }
    }

    public void remove(RouteComponent c) {
        children.remove(c);
    }

    @Override
    public int getTotalDwellMinutes() {
        int total = dwellMinutes;
        for (RouteComponent child : children) {
            total += child.getTotalDwellMinutes();
        }
        return total;
    }


    //provided method
    @Override
    public String toString() {
        return String.format("%s(%dmin) %s", name, dwellMinutes, children);
    }
}

