package com.example;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class Main {
  static void new_executorway() {
    try (ExecutorService executor = Executors.newFixedThreadPool(5)) {
      for (int i = 0; i < 10; i++) {
        final int taskId = i;
        executor.submit(() -> {
          System.out.println("Executing task" + taskId + " in thread "
              + Thread.currentThread().getName());
        });
      }
    } catch (Exception e) {
      System.out.println("Couldnt create ExecutorService");
    }
  }

  static void oldway() {
    // Extend the Thread class
    Thread t1 = new ThreadByExtension("Worker-1");
    t1.start();

    // Implement Runnable
    Thread t2 = new Thread(new RunnableImplementation(), "Worker-2");
    t2.start();
  }

  public static void main(String[] args) {
    new_executorway();
  }
}

class ThreadByExtension extends Thread {
  public ThreadByExtension(String name) {
    super(name);
  }

  @Override
  public void run() {
    System.out.println("Hello world from + " + getName());
  }
}

class RunnableImplementation implements Runnable {
  @Override
  public void run() {
    System.out.println("Running in " + Thread.currentThread().getName());
  }
}
