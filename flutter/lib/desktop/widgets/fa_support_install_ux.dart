import 'package:flutter/material.dart';

/// Normalize the display name only; never change the native service/IPC identity.
String faSupportStatusLabel(String translated) =>
    translated.replaceAll('FASupport', 'F A Support');

Future<bool> confirmFaSupportInstallation(BuildContext context) async =>
    await showDialog<bool>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('Instalar F A Support'),
        content: const Text(
          'O F A Support será instalado neste computador. '
          'Seu ID será preservado sempre que a configuração existente for válida. '
          'O Windows solicitará permissão administrativa.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(dialogContext).pop(false),
            child: const Text('Cancelar'),
          ),
          FilledButton(
            onPressed: () => Navigator.of(dialogContext).pop(true),
            child: const Text('Instalar'),
          ),
        ],
      ),
    ) ?? false;
