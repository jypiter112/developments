import java.util.*;

public class Main {

    static class Tree {

        private Node root;

        public Tree(int value) {
            this.root = new Node(value);
        }

        public Node getRoot() {
            return root;
        }
    }

    static class Node {
        private Node left;
        private Node right;
        private int value;

        public Node(int value) {
            this.value = value;
        }

        public Node getLeft() {
            return left;
        }

        public Node getRight() {
            return right;
        }

        /*  */
    }


    public static Tree random_tree_gen(Random random) {
        Tree t = new Tree(random.nextInt(100));
        int size = random.nextInt(15) + 1; // 1..15 nodes in total
    
        java.util.List<Node> nodes = new java.util.ArrayList<>();
        nodes.add(t.getRoot());
    
        while (nodes.size() < size) {
            Node parent = nodes.get(random.nextInt(nodes.size()));
            Node child = new Node(random.nextInt(100));
    
            if (random.nextBoolean()) {
                if (parent.left == null) {
                    parent.left = child;
                    nodes.add(child);
                }
            } else {
                if (parent.right == null) {
                    parent.right = child;
                    nodes.add(child);
                }
            }
        }
    
        return t;
    }

    private static Integer height(Node root){
        if(root == null) return -1;

        int lHeight = height(root.getLeft());
        int rHeight = height(root.getRight());

        return Integer.max(lHeight, rHeight) + 1;
    }

    public static Integer maxDepth(Tree tree){
        return height(tree.getRoot());
    }

    private static Integer countNodes(Node root){
        if(root == null) return 0;
        return 1 + countNodes(root.getLeft()) + countNodes(root.getRight());
    }

    static int getNodeCount(Tree tree) {
        return countNodes(tree.getRoot());
    }

    public static void main(String[] args) {

        long rnd_seed = Long.parseLong(args[0]);
        Random random = new Random(rnd_seed);

        System.out.println("testataan..");
        for (int i = 0; i < 20; i++) {
            Tree tree = random_tree_gen(random);
            System.out.println("Luotiin uusi puu..");
            System.out.println("Puun syvyys: " + maxDepth(tree));
        }
    }
}
