import os
import socket
import struct

#############
# constants #
#############

END_OF_TRACE = 0

###########
# classes #
###########

class RVFI_DII_Instruction_Packet:
    def __init__(self,  rvfi_insn   = 0, rvfi_time = 0, rvfi_cmd = 0
    ):
        self.rvfi_insn = rvfi_insn
        self.rvfi_time = rvfi_time
        self.rvfi_cmd = rvfi_cmd
        self.padding = 0 # padding is always 0
        self.packet = None # packet should not be initialized
    def unpack_inst_packet(self, inst_packet):
        # insn has 4 bytes, time has 2 bytes and cmd/padding has 1 byte
        inst_packet_tuple = struct.unpack("<IH2B", inst_packet)
        # only instruction needs to be a byte object
        self.rvfi_insn = inst_packet_tuple[0].to_bytes(4, byteorder='little')
        self.rvfi_time = inst_packet_tuple[1]
        self.rvfi_cmd = inst_packet_tuple[2]
        self.padding = inst_packet_tuple[3]
        return self

class RVFI_DII_Execution_Packet:
    def __init__(self,  rvfi_order     = 0,    rvfi_pc_rdata    = 0,    rvfi_pc_wdata   = 0,    rvfi_insn       = 0,
                        rvfi_rs1_data  = 0,    rvfi_rs2_data    = 0,    rvfi_rd_wdata   = 0,    rvfi_mem_addr   = 0,
                        rvfi_mem_rdata = 0,    rvfi_mem_wdata   = 0,    rvfi_mem_rmask  = 0,    rvfi_mem_wmask  = 0,
                        rvfi_rs1_addr  = 0,    rvfi_rs2_addr    = 0,    rvfi_rd_addr    = 0,    rvfi_trap       = 0,
                        rvfi_halt      = 0,    rvfi_intr        = 0,    packet          = None
    ):
        self.rvfi_order     = rvfi_order
        self.rvfi_pc_rdata  = rvfi_pc_rdata
        self.rvfi_pc_wdata  = rvfi_pc_wdata
        self.rvfi_insn      = rvfi_insn
        self.rvfi_rs1_data  = rvfi_rs1_data
        self.rvfi_rs2_data  = rvfi_rs2_data
        self.rvfi_rd_wdata  = rvfi_rd_wdata
        self.rvfi_mem_addr  = rvfi_mem_addr
        self.rvfi_mem_rdata = rvfi_mem_rdata
        self.rvfi_mem_wdata = rvfi_mem_wdata
        self.rvfi_mem_rmask = rvfi_mem_rmask
        self.rvfi_mem_wmask = rvfi_mem_wmask
        self.rvfi_rs1_addr  = rvfi_rs1_addr
        self.rvfi_rs2_addr  = rvfi_rs2_addr
        self.rvfi_rd_addr   = rvfi_rd_addr
        self.rvfi_trap      = rvfi_trap
        self.rvfi_halt      = rvfi_halt
        self.rvfi_intr      = rvfi_intr
        self.packet         = None # raw bytes
        
    # Convert to raw bytes (little-endian format)
    # 10 numbers u_int_64 and 8 numbers u_int_8
    def pack(self):
        self.packet = struct.pack("<10Q8B",
            self.rvfi_order,    
            self.rvfi_pc_rdata, 
            self.rvfi_pc_wdata, 
            self.rvfi_insn,     
            self.rvfi_rs1_data, 
            self.rvfi_rs2_data, 
            self.rvfi_rd_wdata, 
            self.rvfi_mem_addr, 
            self.rvfi_mem_rdata,
            self.rvfi_mem_wdata,
            self.rvfi_mem_rmask,
            self.rvfi_mem_wmask,
            self.rvfi_rs1_addr,
            self.rvfi_rs2_addr, 
            self.rvfi_rd_addr,  
            self.rvfi_trap,     
            self.rvfi_halt,     
            self.rvfi_intr,     
        )
        return self.packet


# This function initializes a TCP socket server for RVFI-DII communication.
def rvfi_dii_socket_init(port):
    server_socket = None

    try:
        # TestRIG uses TCP sockets, not UDP
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind(('localhost', int(port)))
        server_socket.listen(1)
        print("Server is waiting for connection...")

        client_socket, client_address = server_socket.accept()
        print("Client connected from" + str(client_address))

        return server_socket, client_socket

    except OSError as error:
        print("Error: connection unsuccessful - " + str(error))
        if server_socket is not None:
            server_socket.close()
        return None, None
    

# This function handles the RVFI-DII socket server operations,
# including receiving instruction packets and sending execution packets.
def rvfi_dii_socket_server(port):
    server_socket, client_socket = rvfi_dii_socket_init(port)
    if server_socket is None or client_socket is None:
        print("Error: socket server initialization failed.")
        return

    print("Socket server initialized successfully. Checking for version packet.")
    instruction_data = client_socket.recv(8)
    instruction_packet = RVFI_DII_Instruction_Packet()
    instruction_packet.unpack_inst_packet(instruction_data)
    version_insn = instruction_packet.rvfi_insn[::-1].decode('ascii')
    if version_insn == 'VERS':
        print("Version packet received: " + version_insn)
    else:
        print("Error: version packet not received. Received: " + version_insn)
        server_socket.close()
        return

    print("Responding to version packet with version 1 execution packet.")
    #  halt=1 means version 1
    execution_packet = RVFI_DII_Execution_Packet(rvfi_halt=1)
    execution_packet.pack()
    client_socket.sendall(execution_packet.packet)
    server_socket.close()

    ###########################################################################
    # Main Loop: Receive instruction packets and respond with execution packets
    ###########################################################################



if __name__ == "__main__":
    port = os.environ.get("RVFI_DII_PORT")
    if port is None:
        raise SystemExit("Error: RVFI_DII_PORT is not set")

    rvfi_dii_socket_server(port)