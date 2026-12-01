/// State supplied only by the institutional update verifier.
/// No upstream URL or unverified release may enable this action.
enum FaSupportUpdateState {
  unavailable,
  checking,
  current,
  verificationFailed,
  verifiedAvailable,
}

class FaSupportUpdatePolicy {
  const FaSupportUpdatePolicy(this.state);
  final FaSupportUpdateState state;

  bool get available => state == FaSupportUpdateState.verifiedAvailable;

  String get tooltip {
    switch (state) {
      case FaSupportUpdateState.unavailable:
        return 'Atualizador institucional indisponível';
      case FaSupportUpdateState.checking:
        return 'Verificando atualizações';
      case FaSupportUpdateState.current:
        return 'Você está na versão mais recente';
      case FaSupportUpdateState.verificationFailed:
        return 'Não foi possível verificar atualizações';
      case FaSupportUpdateState.verifiedAvailable:
        return 'Nova atualização disponível';
    }
  }
}
