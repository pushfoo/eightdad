"""Exercise the program counter during dispatch and across instructions."""

import pytest

from eightdad.core import Chip8VirtualMachine as VM
from eightdad.core.vm import DEFAULT_EXECUTION_START, INSTRUCTION_LENGTH


def test_counter_points_past_fetched_instruction(monkeypatch):
    vm = VM()
    seen = []
    monkeypatch.setattr(vm, "handle_ixkk", lambda: seen.append(vm.program_counter))
    pytest.helpers.load_and_execute_instruction(vm, 0x6000)
    assert seen == [DEFAULT_EXECUTION_START + INSTRUCTION_LENGTH]


def test_nested_calls_save_the_next_address():
    vm = VM()
    pytest.helpers.load_multiple(vm, 0x2300, 0x6007)
    pytest.helpers.load_multiple(vm, 0x2400, 0x00EE, load_point=0x300)
    pytest.helpers.load_multiple(vm, 0x00EE, load_point=0x400)
    vm.execute_instruction()
    assert vm.stack_top == DEFAULT_EXECUTION_START + INSTRUCTION_LENGTH
    vm.execute_instruction()
    assert vm.stack_top == 0x302
    vm.execute_instruction()
    assert vm.program_counter == 0x302
    vm.execute_instruction()
    assert vm.program_counter == DEFAULT_EXECUTION_START + INSTRUCTION_LENGTH
    vm.execute_instruction()
    assert vm.v_registers[0] == 7
    assert vm.stack_size == 0


def test_skip_only_advances_past_one_extra_instruction():
    vm = VM()
    pytest.helpers.load_multiple(vm, 0x3000, 0x6001, 0x6002)
    vm.execute_instruction()
    assert vm.program_counter == DEFAULT_EXECUTION_START + 2 * INSTRUCTION_LENGTH
    vm.execute_instruction()
    assert vm.v_registers[0] == 2


def test_unhandled_reports_the_faulting_instruction():
    vm = VM()
    pytest.helpers.load_multiple(vm, 0xFFFF, 0x6001)
    fault = vm.dump_current_pc_instruction_raw()
    with pytest.raises(ValueError) as error:
        vm.execute_instruction()
    assert fault in str(error.value)
    assert vm.program_counter == DEFAULT_EXECUTION_START
