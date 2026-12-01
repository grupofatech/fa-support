import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_hbb/desktop/widgets/fa_support_install_ux.dart';

void main() {
  test('status displays the brand with spaces, without changing other text', () {
    expect(faSupportStatusLabel('Conectando à rede do FASupport...'),
        'Conectando à rede do F A Support...');
    expect(faSupportStatusLabel('Pronto para atendimento'), 'Pronto para atendimento');
    expect(faSupportStatusLabel('Connecting to the FASupport network...'),
        'Connecting to the F A Support network...');
  });
  testWidgets('installation confirmation is explicit and cancel is safe', (tester) async {
    var calls = 0;
    await tester.pumpWidget(MaterialApp(home: Scaffold(body: Builder(
      builder: (context) => TextButton(
        onPressed: () async {
          if (await confirmFaSupportInstallation(context)) calls++;
        },
        child: const Text('Abrir'),
      ),
    ))));
    await tester.tap(find.text('Abrir'));
    await tester.pumpAndSettle();
    expect(find.text('Instalar F A Support'), findsOneWidget);
    await tester.tap(find.text('Cancelar'));
    await tester.pumpAndSettle();
    expect(calls, 0);
    await tester.tap(find.text('Abrir'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Instalar'));
    await tester.pumpAndSettle();
    expect(calls, 1);
  });
}
