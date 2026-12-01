/// Native installer admission. Build flags record release admission, not a
/// substitute for real consent/identity evidence. Both default to false.
class FaSupportInstallPolicy {
  const FaSupportInstallPolicy(
      {required this.windows,
      required this.installed,
      required this.disabled,
      required this.nativeName,
      required this.consentGate,
      required this.installGate});
  final bool windows, installed, disabled, consentGate, installGate;
  final String nativeName;
  bool get visible => windows && !installed && !disabled;
  bool get canOpen =>
      visible && nativeName == 'FASupport' && consentGate && installGate;
}
