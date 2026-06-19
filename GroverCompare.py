from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
import numpy as np
import time
import matplotlib.pyplot as plt

def oracle_single(qc, qubits, target):
    n = len(qubits)
    target_bits = format(target, f'0{n}b')
    for i, bit in enumerate(reversed(target_bits)):
        if bit == '0':
            qc.x(qubits[i])
    qc.h(qubits[-1])
    qc.mcx(qubits[:-1], qubits[-1])
    qc.h(qubits[-1])
    for i, bit in enumerate(reversed(target_bits)):
        if bit == '0':
            qc.x(qubits[i])

def oracle_multi(qc, qubits, targets):
    for target in targets:
        oracle_single(qc, qubits, target)

def diffuser(qc, qubits):
    qc.h(qubits)
    qc.x(qubits)
    qc.h(qubits[-1])
    qc.mcx(qubits[:-1], qubits[-1])
    qc.h(qubits[-1])
    qc.x(qubits)
    qc.h(qubits)

def run_grover(n_qubits, targets):
    N = 2 ** n_qubits
    M = len(targets)
    iterations = max(1, round(np.pi / 4 * np.sqrt(N / M)))
    qubits = list(range(n_qubits))
    qc = QuantumCircuit(n_qubits, n_qubits)
    qc.h(qubits)
    for _ in range(iterations):
        oracle_multi(qc, qubits, targets)
        diffuser(qc, qubits)
    qc.measure(qubits, qubits)
    return qc

sim      = AerSimulator()
n_qubits = 4
N        = 2 ** n_qubits

single_times = []
multi_times  = []
m_values     = list(range(1, 6))

print(f"{'M (targets)':<14} {'Single (s)':<14} {'Multi (s)':<14} {'Speedup':<10}")
print("-" * 55)

for M in m_values:
    targets = list(range(M))

    start = time.time()
    for t in targets:
        qc = run_grover(n_qubits, [t])
        sim.run(transpile(qc, sim), shots=1024).result()
    t_single = time.time() - start

    start = time.time()
    qc = run_grover(n_qubits, targets)
    sim.run(transpile(qc, sim), shots=1024).result()
    t_multi = time.time() - start

    single_times.append(t_single)
    multi_times.append(t_multi)

    speedup = t_single / t_multi if t_multi > 0 else 0
    print(f"{M:<14} {t_single:<14.3f} {t_multi:<14.3f} {speedup:<10.2f}x")

plt.figure(figsize=(8, 5))
plt.plot(m_values, single_times, 'o-', label='Single search x M times', color='tomato')
plt.plot(m_values, multi_times,  's-', label='Multi-target search',      color='royalblue')
plt.xlabel('Number of targets (M)')
plt.ylabel('Time (s)')
plt.title("Grover: single vs multi-target search")
plt.legend()
plt.grid(True)
plt.savefig('grover_compare.png', dpi=150, bbox_inches='tight')
print("\nSaved: grover_compare.png")