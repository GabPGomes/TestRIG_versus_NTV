    ###############################################################################
    # import debugpy
    # listen_host, listen_port = debugpy.listen(("localhost", 5678))
    # print("Waiting for Python debugger attach on {}:{}".format(listen_host, listen_port))
    # # Suspend execution until debugger attaches
    # debugpy.wait_for_client()
    # # Break into debugger for user control
    # breakpoint()  # or debugpy.breakpoint() on 3.6 and below
    ###############################################################################

import cocotb
from cocotb.triggers import Timer, RisingEdge, ReadWrite, ReadOnly, NextTimeStep
from cocotb.clock import Clock
from cocotb.binary import BinaryValue
from cocotb.utils import get_sim_time


# Main function to run the testbench simulation.
# It is directly called from the makefile
@cocotb.test()
async def main(dut):
    # Just shows the internal signals
    print(dir(dut))