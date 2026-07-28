package bustracker;
import javax.swing.*;
import java.util.*;
//ListModel for Stops' List
public class StopListModel extends AbstractListModel<BusStop> {

    private ArrayList<BusStop> stopList;


    public StopListModel() {
        this.stopList = new ArrayList<>();
    }


    @Override
    public int getSize() {
        return stopList.size();
    }


    @Override
    public BusStop getElementAt(int index) {
        return stopList.get(index);
    }


    public void addElement(BusStop element) {
        if (element == null) return;


        String newName = element.getName();
        if (findStopByName(newName) != -1) {
            return;
        }

        stopList.add(element);
        int idx = stopList.size() - 1;
        fireIntervalAdded(this, idx, idx);
    }


    public void removeElementAt(int index) {
        stopList.remove(index);
        fireIntervalRemoved(this, index, index);
    }


    public int findStopByName(String name) {
        if (name == null) return -1;
        for (int i = 0; i < stopList.size(); i++) {
            BusStop s = stopList.get(i);
            if (s != null && name.equalsIgnoreCase(s.getName())) {
                return i;
            }
        }
        return -1;
    }
    public void clear() {
        int oldSize = stopList.size();
        if (oldSize > 0) {
            stopList.clear();
            fireIntervalRemoved(this, 0, oldSize - 1);
        }
    }
}
