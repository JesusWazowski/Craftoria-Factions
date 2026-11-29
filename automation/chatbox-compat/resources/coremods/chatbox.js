// Advanced Peripherals 0.8.2a: console /say may have no world context.
function initializeCoreMod() {
  var O = Java.type('org.objectweb.asm.Opcodes');
  var InsnList = Java.type('org.objectweb.asm.tree.InsnList');
  var VarInsnNode = Java.type('org.objectweb.asm.tree.VarInsnNode');
  var MethodInsnNode = Java.type('org.objectweb.asm.tree.MethodInsnNode');
  var JumpInsnNode = Java.type('org.objectweb.asm.tree.JumpInsnNode');
  var LabelNode = Java.type('org.objectweb.asm.tree.LabelNode');
  var InsnNode = Java.type('org.objectweb.asm.tree.InsnNode');
  return { safeChatboxCommand: {
    target: { type: 'METHOD', class: 'de.srendi.advancedperipherals.common.events.Events',
      methodName: 'onCommand', methodDesc: '(Lnet/neoforged/neoforge/event/CommandEvent;)V' },
    transformer: function(node) {
      var code = Java.from(node.instructions.toArray()).filter(function(i) { return i.getOpcode() >= 0; });
      // Guard immediately after AP obtains its source, before cancellation or publishing.
      var matches = code.filter(function(i) { return i.getOpcode() === O.ASTORE && i.var === 6; });
      var levels = code.filter(function(i) { return i.getOpcode() === O.INVOKEVIRTUAL
        && i.owner === 'net/minecraft/commands/CommandSourceStack' && i.name === 'getLevel'; });
      if (matches.length !== 1 || levels.length !== 1 || code.length !== 83) {
        throw new Error('Unexpected Advanced Peripherals 0.8.2a onCommand bytecode');
      }
      var ready = new LabelNode();
      var guard = new InsnList();
      guard.add(new VarInsnNode(O.ALOAD, 6));
      guard.add(new MethodInsnNode(O.INVOKEVIRTUAL, 'net/minecraft/commands/CommandSourceStack',
        'getLevel', '()Lnet/minecraft/server/level/ServerLevel;', false));
      guard.add(new JumpInsnNode(O.IFNONNULL, ready));
      guard.add(new InsnNode(O.RETURN));
      guard.add(ready);
      node.instructions.insert(matches[0], guard);
      return node;
    }
  } };
}
