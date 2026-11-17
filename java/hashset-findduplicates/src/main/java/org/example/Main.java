package org.example;

import java.util.*;

public class Main {
    static class Henkilo {
        String fname;
        String lname;
        int age;

        Henkilo(String fname, String lname, int age) {
            this.fname = fname;
            this.lname = lname;
            this.age = age;
        }

        @Override
        public boolean equals(Object o) {
            if (this == o) return true;
            if (o == null || getClass() != o.getClass()) return false;
            Henkilo h = (Henkilo) o;
            return age == h.age &&
                    fname.equals(h.fname) &&
                    lname.equals(h.lname);
        }

        @Override
        public int hashCode() {
            return Objects.hash(fname, lname, age);
        }

        @Override
        public String toString() {
            return "Henkilo(" + fname + "," + lname + "," + age + ")";
        }
    }

    static String[] fnames = {"Erkki","Pekka","Paavo","Pasi","Jaakko","Sanna","Nina","Vilho"};
    static String[] lnames = {"Kaila","Rantala","Nevalainen","Liljeberg","Järvi","Hirvola","Reini","Kivihalme"};

    static Random rand  = new Random();

    static Henkilo getPerson() {
        String f = fnames[rand.nextInt(fnames.length)];
        String l = lnames[rand.nextInt(lnames.length)];
        int a = 30 + rand.nextInt(21); // 30..50 inclusive
        return new Henkilo(f, l, a);
    }

    public static void main(String[] args) {
        HashSet<Henkilo> uniikitHenkilot = new HashSet<>();
        Henkilo viimeisin = getPerson();

        while(uniikitHenkilot.add(viimeisin)){
            viimeisin = getPerson();
        }

        System.out.println(viimeisin);
        System.out.println("Henkilöitä: "+ (uniikitHenkilot.size() + 1));
    }
}
