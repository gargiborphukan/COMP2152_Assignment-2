"""
Author: <Gargi Borphukan>
Assignment: #2
Description: Port Scanner — A tool that scans a target machine for open network ports
"""

# TODO: Import the required modules (Step ii)
# socket, threading, sqlite3, os, platform, datetime
import socket
import threading
import sqlite3
import os
import platform
import datetime

# TODO: Print Python version and OS name (Step iii)
print ("Python version: ", platform.python_version()),
print("Operating System: ",os.name)


# TODO: Create the common_ports dictionary (Step iv)
# Add a 1-line comment above it explaining what it stores
# this directory maps common port numbers to their service names
common_ports ={
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    110: "POP3",
    143: "IMAP",
    443: "HTTPS",
    3306: "MySQL",
    3389: "RDP",
    8080: "HTTP-Alt"
}



# TODO: Create the NetworkTool parent class (Step v)
# - Constructor: takes target, stores as private self.__target
# - @property getter for target
# - @target.setter with empty string validation
# - Destructor: prints "NetworkTool instance destroyed"

# parent class representing a generic network tool
class NetworkTool : # constructor to initalize target
    def _init_(self, target): # private variable
        self._target = target

    @property  #getter method
    def target(self):
        return self._target
    
    @target.setter  # setter method with validation
    def target(self,value):
        if value == "":
            print("Error: Target cannot be empty")
        else:
            self._target = value

    def _del_(self):  #destructor
        print("NetworkTool instance destroyed")            
     
    

# Q3: What is the benefit of using @property and @target.setter?
# TODO: the @property decorator allows controlled access to a private variable
# like a public attribute. The setter ensures validation (like preventing empty targets)
#before assigning values. this improves data security and prevents invalid 
#input from breaking the program.


# Q1: How does PortScanner reuse code from NetworkTool?
# TODO: portscanner inherits from networktool so it automatically gets access to the 
#target attribute and its getter/setter methods.This avoids rewritn the same code
#again.it uses super()._init_(target) to initialize the parent class, demonstarting
# #code reuse through inheritance. 

# TODO: Create the PortScanner child class that inherits from NetworkTool (Step vi)
# - Constructor: call super().__init__(target), initialize self.scan_results = [], self.lock = threading.Lock()
# - Destructor: print "PortScanner instance destroyed", call super().__del__()

#child class for scanning ports
class PortScanner(NetworkTool) :
    #constructor initializes parent + extra variable
    def _init_(self,target):
        super()._init_(target) 
        self.scan_results = []   # stores scan results
        self.lock = threading.Lock()  #ensures thread safety


    #dectructor
    def _del_(self):
        print("PortScanner instance destroyed") 
        super()._del_()  
     
# - scan_port(self, port):

#     Q4: What would happen without try-except here?
#   without try-except any socket error would crash the entire program.this would
#   stop scanning prematurely.
#
#     - try-except with socket operations
#     - Create socket, set timeout, connect_ex
#     - Determine Open/Closed status
#     - Look up service name from common_ports (use "Unknown" if not found)
#     - Acquire lock, append (port, status, service_name) tuple, release lock
#     - Close socket in finally block
#     - Catch socket.error, print error message

def scan_port(self, port):
        try:
          sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
          sock.settimeout(1)

          result = sock.connect_ex((self.target, port))

          if  result == 0:
            status = "Open"
          else:
            status = "Closed"

          service = common_ports.get(port,"Unknown")

          self.lock .acquire()
          self.scan_results.append((port,  status, service))
          self.lock.release

          sock.close()

        except socket.error as e:
            print(f"Error scanning port {port}: {e}")
      
#
# - get_open_ports(self):
#     - Use list comprehension to return only "Open" results
def get_open_ports(self):
    open_list = []
    for item in  self.scan_results:
        if item[1] == "Open":
          open_list.append(item)
    return open_list        
            
#
# Q2: Why do we use threading instead of scanning one port at a time?
#  threading allows multiple ports to be scanned at the same time instaed of
# sequentially.this significantly reduces total scan time,especially when scanning 
# large port ranges.without threading, the program would be much slower because
# each port would wait for the previous one to finish.  
#
# - scan_range(self, start_port, end_port):
#     - Create threads list
#     - Create Thread for each port targeting scan_port
#     - Start all threads (one loop)
#     - Join all threads (separate loop)
def scan_range(self, start_port, end_port):
    threads = []

    for port in range(self, start_port, end_port):
        t = threading.Thread(target=self.scan_port, args=(port,))
        threads.append(t)

    for t in threads:
        t.start()

    for t in threads:
        t.join()        

# TODO: Create save_results(target, results) function (Step vii)
# - Connect to scan_history.db
# - CREATE TABLE IF NOT EXISTS scans (id, target, port, status, service, scan_date)
# - INSERT each result with datetime.datetime.now()
# - Commit, close
# - Wrap in try-except for sqlite3.Error


def save_results(target, results):
    try:
       conn = sqlite3.connect("scan_history.db")
       cursor = conn.cursor

       cursor.execute("""
       CREATE TABLE IF NOT EXISTS scan(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          target TEXT,
          port INTEGER,
          status TEXT,
          service TEXT,
          scan_date TEXT,            
        )               
        """ )
       for port, status, service in results:
           cursor.execute(
               "INSERT INTO scans(target, port, status, service, scan_date) VALUE(?,?,?,?,?)",
               (target, port, status, service, str(datetime.datetime.now()))
           )

       conn.commit()   
       conn.close()
       
    except sqlite3.Error:
        print("Databse Error")   

# TODO: Create load_past_scans() function (Step viii)
# - Connect to scan_history.db
# - SELECT all from scans
# - Print each row in readable format
# - Handle missing table/db: print "No past scans found."
# - Close connection

def load_past_scans():
    try:
        conn = sqlite3.connect("scan_history.db")
        cursor = conn.cursor

        cursor.execute("SELECT target, port, status, service, scan_date FROM scans")
        rows = cursor.fetchall()

        for row in rows:
            print(f"[{row[4]}] {row[0]} : Port {row[1]} ({row[3]})- {row[2]}")
        conn.close()

    except sqlite3.Error:
        print("No past scans found.")    

# ============================================================
# MAIN PROGRAM
# ============================================================
if __name__ == "__main__":
    
    # TODO: Get user input with try-except (Step ix)
    # - Target IP (default "127.0.0.1" if empty)
    # - Start port (1-1024)
    # - End port (1-1024, >= start port)
    # - Catch ValueError: "Invalid input. Please enter a valid integer."
    # - Range check: "Port must be between 1 and 1024."

  target = input("Enter target ip(default 127.0.0.1): ")
  if target == "":
      target = "127.0.0.1"
   
  try:
      start_port = int(input("enter start port between 1 and 1024): "))
      end_port = int(input("enter end port between 1 and 1024): "))

      if start_port < 1 or end_port > 1024:
          print("Port must be between 1 and 1024.")
          exit()

      if end_port < start_port:  
          print(" End port must be >= start port.")  
          exit()

  except ValueError:
      print("Invalid input. Please enter a valid integer.")
      exit()       





    # TODO: After valid input (Step x)
    # - Create PortScanner object
    # - Print "Scanning {target} from port {start} to {end}..."
    # - Call scan_range()
    # - Call get_open_ports() and print results
    # - Print total open ports found
    # - Call save_results()
    # - Ask "Would you like to see past scan history? (yes/no): "
    # - If "yes", call load_past_scans()

scanner = PortScanner(target)

print(f"Scanning {target} from port {start_port} to {end_port}...")
scanner.scan_range(start_port, end_port)

open_ports = scanner.get_open_ports()

print(f"\n--- Scan Results for {target}--")
for port, status, service in open_ports:
    print(f"Port{port}:m{status} ({service})")

print("------")
print("Totak open ports found: ",len(open_ports))

save_results(target, scanner.scan_results)

choice = input("Would you like to see past scan history? (yes/no): ")
if choice == "yes/Yes/YES":
    load_past_scans()


# Q5: New Feature Proposal
# TODO: Your 2-3 sentence description here... (Part 2, Q5)
# Diagram: See diagram_studentID.png in the repository root
