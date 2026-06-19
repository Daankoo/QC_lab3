from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
import numpy as np

def oracle_multi(qc, qubits, targets):
    n = len(qubits)
    for target in targets:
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

def grover_multi(n_qubits, targets):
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

n_qubits = 4
targets  = [3, 7, 11]

qc     = grover_multi(n_qubits, targets)
sim    = AerSimulator()
result = sim.run(transpile(qc, sim), shots=1024).result()
counts = result.get_counts()

print(f"Searching for: {targets}")
print(f"Iterations: {max(1, round(np.pi / 4 * np.sqrt(2**n_qubits / len(targets))))}")
print(f"Top results: {dict(sorted(counts.items(), key=lambda x: -x[1])[:6])}")

found = [int(k, 2) for k, v in counts.items() if v > 50]
print(f"Found: {sorted(found)}")
print(f"Correct: {sorted(found) == sorted(targets)}")