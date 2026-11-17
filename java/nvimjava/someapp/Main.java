// Source - https://stackoverflow.com/a/1359702
// Posted by Chi, modified by community. See post 'Timeline' for change history
// Retrieved 2026-11-01, License - CC BY-SA 3.0

import java.net.*;
import java.io.*;

class URLConnectionReader {
  public URLConnectionReader(String url) {
    URL yahoo = new URL(url);
    URLConnection yc = yahoo.openConnection();
    BufferedReader in = new BufferedReader(
        new InputStreamReader(
            yc.getInputStream()));
    String inputLine;

    while ((inputLine = in.readLine()) != null)
      System.out.println(inputLine);
    in.close();
  }
}

public class Main {
  public static void main(String[] args) {
    URLConnectionReader(args[1]);
  }
}
