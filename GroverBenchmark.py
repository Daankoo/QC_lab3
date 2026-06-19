from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
import numpy as np
import time
import matplotlib.pyplot as plt

def oracle(qc, qubits, target):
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

def diffuser(qc, qubits):
    qc.h(qubits)
    qc.x(qubits)
    qc.h(qubits[-1])
    qc.mcx(qubits[:-1], qubits[-1])
    qc.h(qubits[-1])
    qc.x(qubits)
    qc.h(qubits)

def grover(n_qubits, target):
    N = 2 ** n_qubits
    iterations = max(1, round(np.pi / 4 * np.sqrt(N)))
    qubits = list(range(n_qubits))
    qc = QuantumCircuit(n_qubits, n_qubits)
    qc.h(qubits)
    for _ in range(iterations):
        oracle(qc, qubits, target)
        diffuser(qc, qubits)
    qc.measure(qubits, qubits)
    return qc

sim = AerSimulator()
qubit_counts = list(range(2, 16))
times = []

print(f"{'Qubits':<8} {'Elements':<12} {'Iterations':<12} {'Time (s)':<10}")
print("-" * 45)

for n in qubit_counts:
    N = 2 ** n
    iterations = max(1, round(np.pi / 4 * np.sqrt(N)))
    target = N // 2

    start = time.time()
    qc = grover(n, target)
    sim.run(transpile(qc, sim), shots=1).result()
    elapsed = time.time() - start

    times.append(elapsed)
    print(f"{n:<8} {N:<12} {iterations:<12} {elapsed:<10.3f}")

plt.figure(figsize=(10, 5))

plt.subplot(1, 2, 1)
plt.plot(qubit_counts, times, 'o-', color='royalblue')
plt.xlabel('Number of qubits')
plt.ylabel('Time (s)')
plt.title("Grover's algorithm: time vs qubits")
plt.grid(True)

plt.subplot(1, 2, 2)
elements = [2**n for n in qubit_counts]
plt.plot(elements, times, 'o-', color='tomato')
plt.xlabel('Number of elements (N)')
plt.ylabel('Time (s)')
plt.title("Grover's algorithm: time vs elements")
plt.xscale('log')
plt.grid(True)

plt.tight_layout()
plt.savefig('grover_benchmark.png', dpi=150, bbox_inches='tight')
print("\nSaved: grover_benchmark.png")