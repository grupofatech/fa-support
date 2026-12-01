import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_hbb/desktop/widgets/fa_support_install_policy.dart';

void main() {
  FaSupportInstallPolicy policy(
          {bool windows = true,
          bool installed = false,
          bool disabled = false,
          String name = 'FASupport',
          bool consent = true,
          bool gate = true}) =>
      FaSupportInstallPolicy(
          windows: windows,
          installed: installed,
          disabled: disabled,
          nativeName: name,
          consentGate: consent,
          installGate: gate);
  test('portable admitted: show and enable', () {
    expect(policy().visible, isTrue);
    expect(policy().canOpen, isTrue);
  });
  test('installed: hide', () {
    expect(policy(installed: true).visible, isFalse);
    expect(policy(installed: true).canOpen, isFalse);
  });
  test('non Windows and forbidden install: hide', () {
    expect(policy(windows: false).visible, isFalse);
    expect(policy(disabled: true).canOpen, isFalse);
  });
  test('upstream identity cannot install through custom surface', () {
    expect(policy(name: 'RustDesk').visible, isTrue);
    expect(policy(name: 'RustDesk').canOpen, isFalse);
  });
  test('both gates required', () {
    expect(policy(consent: false).canOpen, isFalse);
    expect(policy(gate: false).canOpen, isFalse);
  });
}
