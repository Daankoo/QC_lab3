from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
import numpy as np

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
    n = len(qubits)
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

n_qubits = 4
target   = 11

qc     = grover(n_qubits, target)
sim    = AerSimulator()
result = sim.run(transpile(qc, sim), shots=1024).result()
counts = result.get_counts()

print(f"Searching for: {target} (binary: {format(target, f'0{n_qubits}b')})")
print(f"Iterations: {max(1, round(np.pi / 4 * np.sqrt(2**n_qubits)))}")
print(f"Top results: {dict(sorted(counts.items(), key=lambda x: -x[1])[:3])}")

top = max(counts, key=counts.get)
print(f"Found: {int(top, 2)} — {'correct' if int(top, 2) == target else 'wrong'}")