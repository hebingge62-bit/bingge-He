package bustracker;

import javax.swing.table.AbstractTableModel;
import java.util.ArrayList;
import java.util.List;
//Table model for JTable needed to store ETA
public class EtaTableModel extends AbstractTableModel {
	private List<Bus> data = new ArrayList<>();
    private List<String> etaMessages = new ArrayList<>();
    private final String[] columnNames = {"Bus Number", "ETA Message"};    

    public void addEtaMessage(String msg) {
        //Add to list
        etaMessages.add(msg);
    	//fire event
        fireTableDataChanged();
    }
    
    public void addBus(Bus bus) {
    	//Add to list
        data.add(bus);
    	//fire event
        fireTableDataChanged();
    }

    @Override
    public int getRowCount() {
        //return count
        return data.size();
    }

    @Override
    public int getColumnCount() {
        //return count
        return columnNames.length;
    }

    @Override
    public Object getValueAt(int rowIndex, int columnIndex) {
        if (rowIndex < 0 || rowIndex >= getRowCount()) return null;

        switch (columnIndex) {
            case 0:
                return data.get(rowIndex).getBusNumber();   // Bus Number
            case 1:
                return etaMessages.get(rowIndex);           // ETA Message
            default:
                return null;
        }

    }

    @Override
    public String getColumnName(int column) {
        return columnNames[column];
    }
    
    public Bus getBusAt(int row) {
        //return bust at a specific row index
        return data.get(row);
    }
}
