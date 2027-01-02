import javax.swing.*;
import javax.swing.tree.*;
import java.awt.*;
import java.awt.event.*;
import java.io.File;

public class FileBrowserFrame extends JFrame implements ActionListener {
    private JTree tree;
    private DefaultTreeModel treeModel;
    private DefaultMutableTreeNode rootNode;
    private JTextField pathField;
    private JLabel statusLabel;
    private JTextArea detailArea;
    private Entry compositeRoot;

    public FileBrowserFrame() {
        setTitle("Composite Pattern - File Browser");
        setSize(900, 650);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLocationRelativeTo(null);

        JPanel mainPanel = new JPanel(new BorderLayout(10, 10));
        mainPanel.setBorder(BorderFactory.createEmptyBorder(10, 10, 10, 10));
        mainPanel.setBackground(new Color(245, 245, 250));

        // Title
        JLabel titleLabel = new JLabel("\uD83D\uDCC1 Composite Pattern - File Browser", JLabel.CENTER);
        titleLabel.setFont(new Font("Microsoft YaHei", Font.BOLD, 22));
        titleLabel.setForeground(new Color(30, 60, 110));
        mainPanel.add(titleLabel, BorderLayout.NORTH);

        // Top panel - Path input
        JPanel topPanel = new JPanel(new BorderLayout(5, 0));
        topPanel.setBackground(new Color(245, 245, 250));
        topPanel.add(new JLabel(" Path: "), BorderLayout.WEST);

        pathField = new JTextField(System.getProperty("user.dir"));
        pathField.setFont(new Font("Consolas", Font.PLAIN, 14));
        topPanel.add(pathField, BorderLayout.CENTER);

        JButton browseBtn = new JButton("Browse");
        browseBtn.setBackground(new Color(70, 130, 180));
        browseBtn.setForeground(Color.WHITE);
        browseBtn.setFocusPainted(false);
        browseBtn.addActionListener(this);
        topPanel.add(browseBtn, BorderLayout.EAST);

        mainPanel.add(topPanel, BorderLayout.PAGE_START);

        // Center - Split pane with tree and details
        rootNode = new DefaultMutableTreeNode("Root");
        treeModel = new DefaultTreeModel(rootNode);
        tree = new JTree(treeModel);
        tree.setCellRenderer(new FileTreeCellRenderer());
        tree.setFont(new Font("Microsoft YaHei", Font.PLAIN, 14));
        tree.setRowHeight(24);
        JScrollPane treeScroll = new JScrollPane(tree);
        treeScroll.setBorder(BorderFactory.createTitledBorder("Directory Tree (Composite Structure)"));

        detailArea = new JTextArea();
        detailArea.setFont(new Font("Consolas", Font.PLAIN, 13));
        detailArea.setEditable(false);
        JScrollPane detailScroll = new JScrollPane(detailArea);
        detailScroll.setBorder(BorderFactory.createTitledBorder("Details / Print Output"));

        JSplitPane splitPane = new JSplitPane(JSplitPane.HORIZONTAL_SPLIT, treeScroll, detailScroll);
        splitPane.setDividerLocation(400);
        mainPanel.add(splitPane, BorderLayout.CENTER);

        // Bottom panel - Buttons and status
        JPanel bottomPanel = new JPanel(new BorderLayout());
        bottomPanel.setBackground(new Color(230, 235, 245));

        JPanel buttonPanel = new JPanel(new FlowLayout(FlowLayout.CENTER, 10, 5));
        buttonPanel.setBackground(new Color(230, 235, 245));

        String[] btnLabels = {"Load Directory", "Show Composite", "Expand All", "Collapse All", "Clear"};
        Color[] btnColors = {
            new Color(70, 130, 180),
            new Color(100, 70, 160),
            new Color(60, 140, 80),
            new Color(180, 120, 50),
            new Color(120, 120, 120)
        };

        for (int i = 0; i < btnLabels.length; i++) {
            JButton btn = new JButton(btnLabels[i]);
            btn.setBackground(btnColors[i]);
            btn.setForeground(Color.WHITE);
            btn.setFocusPainted(false);
            btn.setFont(new Font("Microsoft YaHei", Font.PLAIN, 12));
            btn.addActionListener(this);
            buttonPanel.add(btn);
        }

        statusLabel = new JLabel(" Ready - Enter a path and click Browse or Load Directory");
        statusLabel.setFont(new Font("Microsoft YaHei", Font.PLAIN, 12));
        statusLabel.setForeground(new Color(80, 80, 80));

        bottomPanel.add(buttonPanel, BorderLayout.NORTH);
        bottomPanel.add(statusLabel, BorderLayout.SOUTH);

        mainPanel.add(bottomPanel, BorderLayout.SOUTH);

        add(mainPanel);

        setVisible(true);

        // Defer loading so the window paints first, then load
        SwingUtilities.invokeLater(() -> {
            try {
                loadDirectory(pathField.getText());
            } catch (Exception ex) {
                String msg = ex.toString();
                ex.printStackTrace();
                statusLabel.setText(" Error: " + msg);
                detailArea.setText("ERROR loading directory:\n" + msg);
                JOptionPane.showMessageDialog(this,
                    "Failed to load: " + pathField.getText() + "\n" + msg,
                    "Load Error", JOptionPane.ERROR_MESSAGE);
            }
        });
    }

    @Override
    public void actionPerformed(ActionEvent e) {
        String cmd = e.getActionCommand();

        switch (cmd) {
            case "Browse":
                JFileChooser chooser = new JFileChooser();
                chooser.setFileSelectionMode(JFileChooser.DIRECTORIES_ONLY);
                if (chooser.showOpenDialog(this) == JFileChooser.APPROVE_OPTION) {
                    pathField.setText(chooser.getSelectedFile().getAbsolutePath());
                    loadDirectory(pathField.getText());
                }
                break;
            case "Load Directory":
                loadDirectory(pathField.getText());
                break;
            case "Show Composite":
                showComposite();
                break;
            case "Expand All":
                expandAll(tree, new TreePath(rootNode), true);
                break;
            case "Collapse All":
                expandAll(tree, new TreePath(rootNode), false);
                break;
            case "Clear":
                detailArea.setText("");
                break;
        }
    }

    private void loadDirectory(String path) {
        System.out.println("[DEBUG] loadDirectory called with: " + path);
        File dir = new File(path);
        System.out.println("[DEBUG] dir.exists=" + dir.exists() + " dir.isDir=" + dir.isDirectory());
        if (!dir.exists() || !dir.isDirectory()) {
            JOptionPane.showMessageDialog(this, "Invalid directory: " + path,
                    "Error", JOptionPane.ERROR_MESSAGE);
            return;
        }

        // Build composite structure
        compositeRoot = buildComposite(dir);
        System.out.println("[DEBUG] compositeRoot built: " + compositeRoot.getName() + " size=" + compositeRoot.getSize());

        // Build JTree
        rootNode = createTreeNode(compositeRoot);
        System.out.println("[DEBUG] treeNode created, children=" + rootNode.getChildCount());
        treeModel.setRoot(rootNode);
        treeModel.reload();
        System.out.println("[DEBUG] treeModel root set and reloaded");

        // Auto-expand first level
        tree.expandPath(new TreePath(rootNode));

        statusLabel.setText(" Loaded: " + path + " | Total size: " + formatSize(compositeRoot.getSize()));
    }

    private Entry buildComposite(File file) {
        return buildComposite(file, 0);
    }

    private Entry buildComposite(File file, int depth) {
        // Limit depth to avoid stack overflow on deep directory trees
        if (depth > 20) {
            System.out.println("[DEBUG] Max depth reached at: " + file.getAbsolutePath());
            return new FileEntry(file.getName() + " (too deep)", 0);
        }

        if (file.isDirectory()) {
            Directory dir = new Directory(file.getName());
            File[] children;
            try {
                children = file.listFiles();
            } catch (SecurityException se) {
                System.out.println("[DEBUG] Access denied: " + file.getAbsolutePath());
                return dir;
            }
            if (children != null) {
                int count = 0;
                for (File child : children) {
                    if (count++ > 500) {  // Limit files per directory
                        System.out.println("[DEBUG] Too many files in: " + file.getAbsolutePath());
                        break;
                    }
                    try {
                        dir.add(buildComposite(child, depth + 1));
                    } catch (Exception e) {
                        System.out.println("[DEBUG] Skipping: " + child.getAbsolutePath() + " - " + e);
                    }
                }
            }
            return dir;
        } else {
            long len = file.length();
            int size = (len > Integer.MAX_VALUE) ? Integer.MAX_VALUE : (int) len;
            return new FileEntry(file.getName(), size);
        }
    }

    private DefaultMutableTreeNode createTreeNode(Entry entry) {
        DefaultMutableTreeNode node = new DefaultMutableTreeNode(entry);
        if (entry instanceof Directory) {
            Directory dir = (Directory) entry;
            for (Entry child : dir.getEntries()) {
                node.add(createTreeNode(child));
            }
        }
        return node;
    }

    private void showComposite() {
        if (compositeRoot == null) return;

        StringBuilder sb = new StringBuilder();
        sb.append("=== Composite Pattern Print Output ===\n\n");
        compositeRoot.printList("");

        sb.append("\n=== Structure Analysis ===\n");
        sb.append("Root: ").append(compositeRoot.getName()).append("\n");
        sb.append("Total Size: ").append(formatSize(compositeRoot.getSize())).append("\n");
        if (compositeRoot instanceof Directory) {
            sb.append("Entries: ").append(((Directory) compositeRoot).getEntries().size()).append("\n");
        }
        sb.append("\n=== Design Pattern Used ===\n");
        sb.append("- Component: Entry (abstract class)\n");
        sb.append("- Leaf: FileEntry (files)\n");
        sb.append("- Composite: Directory (contains files + subdirs)\n");
        sb.append("- Client: FileBrowserFrame (uses the composite tree)\n");

        detailArea.setText(sb.toString());
    }

    private void expandAll(JTree tree, TreePath path, boolean expand) {
        DefaultMutableTreeNode node = (DefaultMutableTreeNode) path.getLastPathComponent();
        for (int i = 0; i < node.getChildCount(); i++) {
            TreePath childPath = path.pathByAddingChild(node.getChildAt(i));
            expandAll(tree, childPath, expand);
        }
        if (expand) {
            tree.expandPath(path);
        } else {
            tree.collapsePath(path);
        }
    }

    private String formatSize(int size) {
        if (size < 1024) return size + " B";
        if (size < 1024 * 1024) return String.format("%.1f KB", size / 1024.0);
        return String.format("%.2f MB", size / (1024.0 * 1024));
    }

    // Custom tree cell renderer
    static class FileTreeCellRenderer extends DefaultTreeCellRenderer {
        @Override
        public Component getTreeCellRendererComponent(JTree tree, Object value, boolean sel,
                                                       boolean expanded, boolean leaf, int row, boolean hasFocus) {
            super.getTreeCellRendererComponent(tree, value, sel, expanded, leaf, row, hasFocus);

            DefaultMutableTreeNode node = (DefaultMutableTreeNode) value;
            Object obj = node.getUserObject();
            if (obj instanceof Entry) {
                Entry entry = (Entry) obj;
                setText(entry.getName() + "  [" + formatSize(entry.getSize()) + "]");
                if (entry instanceof Directory) {
                    setIcon(UIManager.getIcon("FileView.directoryIcon"));
                    setFont(getFont().deriveFont(Font.BOLD));
                } else {
                    setIcon(UIManager.getIcon("FileView.fileIcon"));
                    setFont(getFont().deriveFont(Font.PLAIN));
                }
            }
            return this;
        }

        private String formatSize(int size) {
            if (size < 1024) return size + " B";
            if (size < 1024 * 1024) return String.format("%.1f KB", size / 1024.0);
            return String.format("%.2f MB", size / (1024.0 * 1024));
        }
    }
}
