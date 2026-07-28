package bustracker;
import java.util.*;

public class Driver {
    private String name="";
    public static final int MAX_BUSES=3;
    private ArrayList<Bus> buses;
    public Driver(String name){
        this.name=name;
        this.buses=new ArrayList<>();
    }
    public boolean canAssign(){
        if(buses.size()<MAX_BUSES){
            return true;
        }else{
            return false;
        }
    }
    public String  getName(){
        return name;
    }
    public ArrayList<Bus> getBuses() {
        return buses;
    }
    public void allocate(Bus b){
        buses.add(b);
    }
    public String toString(){
        return "Driver:" + name +"\n"+ buses.toString();
    }
}
