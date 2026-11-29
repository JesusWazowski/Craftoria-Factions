import java.nio.file.*;
import java.util.*;
import java.util.zip.ZipFile;
import javax.script.*;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.*;

/** Executes AP's actual onCommand bytecode against controlled command contexts. */
public class ChatboxTransformCheck {
    public static int published;
    public static class Level { public Object dimension() { return this; } }
    public interface Component { String getString(); }
    public static class Profile { public String getName() { return "player"; } }
    public static class Entity {
        public UUID getUUID() { return new UUID(0, 0); }
        public Component getName() { return () -> "entity"; }
    }
    public static class Player extends Entity { public Profile getGameProfile() { return new Profile(); } }
    public static class Source {
        public Level level;
        public Level getLevel() { return level; }
        public Entity getEntity() { return null; }
        public Object getPosition() { return new Object(); }
    }
    public static class Builder {
        public Source source = new Source();
        public String name = "say";
        public String message = "hello";
        public Object getCommand() { return this; }
        public Object getSource() { return source; }
        public Builder build(String ignored) { return this; }
    }
    public static class Parse { public Builder context = new Builder(); public Builder getContext() { return context; } }
    public static class Event {
        public Parse parse = new Parse(); public boolean canceled;
        public Throwable getException() { return null; }
        public Parse getParseResults() { return parse; }
        public void setCanceled(boolean value) { canceled = value; }
    }
    public static class Message { public static Component getMessage(Builder context, String ignored) { return () -> context.message; } }
    public static class Record { public Record(UUID id, String name, String text, boolean hidden, Object dim, Object pos) {} }
    public static String getCommandName(Builder builder) { return builder.name; }
    public static void putChatMessage(Record record) { published++; }
    static class Loader extends ClassLoader { Class<?> define(byte[] bytes) { return defineClass(null, bytes, 0, bytes.length); } }
    public static void main(String[] args) throws Exception {
        ScriptEngine engine = new org.openjdk.nashorn.api.scripting.NashornScriptEngineFactory().getScriptEngine();
        engine.eval(Files.readString(Path.of(args[0])));
        engine.eval("var spec = initializeCoreMod().safeChatboxCommand;");
        ClassNode original = new ClassNode();
        try (ZipFile jar = new ZipFile(args[1])) {
            new ClassReader(jar.getInputStream(jar.getEntry("de/srendi/advancedperipherals/common/events/Events.class"))).accept(original, 0);
        }
        MethodNode method = original.methods.stream().filter(m -> m.name.equals("onCommand")).findFirst().orElseThrow();
        System.out.println("Native executable instructions: " + Arrays.stream(method.instructions.toArray()).filter(i -> i.getOpcode() >= 0).count());
        Event event = new Event();
        try { fixture(original, method).getMethod("onCommand", Event.class).invoke(null, event); throw new AssertionError(); }
        catch (java.lang.reflect.InvocationTargetException expected) { check(expected.getCause() instanceof NullPointerException); }
        engine.put("method", method);
        engine.eval("spec.transformer(method)");
        method.maxStack = Math.max(method.maxStack, 1);
        new Analyzer<>(new BasicVerifier()).analyze(original.name, method);
        Class<?> patched = fixture(original, method);
        var call = patched.getMethod("onCommand", Event.class);
        published = 0;
        call.invoke(null, event); check(published == 0 && !event.canceled);
        event.parse.context.message = "$private";
        call.invoke(null, event); check(published == 0 && !event.canceled);
        event.parse.context.source.level = new Level();
        call.invoke(null, event); check(published == 1 && event.canceled);
        event.canceled = false; event.parse.context.message = "public";
        call.invoke(null, event); check(published == 2 && !event.canceled);
        event.parse.context.name = "list";
        call.invoke(null, event); check(published == 2);
        boolean rejected = false;
        try { engine.eval("spec.transformer(method)"); } catch (ScriptException expected) { rejected = true; }
        check(rejected);
        System.out.println("Original null-world crash reproduced; patched null-world say, private/public chatbox messages, unrelated commands and mismatch rejection passed.");
    }
    static Class<?> fixture(ClassNode original, MethodNode method) {
        Map<String,String> names = new HashMap<>();
        names.put(original.name, Type.getInternalName(ChatboxTransformCheck.class));
        String[][] types = {
            {"net/neoforged/neoforge/event/CommandEvent", "Event"},
            {"com/mojang/brigadier/ParseResults", "Parse"},
            {"com/mojang/brigadier/context/CommandContextBuilder", "Builder"},
            {"com/mojang/brigadier/context/CommandContext", "Builder"},
            {"net/minecraft/commands/CommandSourceStack", "Source"},
            {"net/minecraft/server/level/ServerLevel", "Level"},
            {"net/minecraft/network/chat/Component", "Component"},
            {"net/minecraft/world/entity/Entity", "Entity"},
            {"net/minecraft/world/entity/player/Player", "Player"},
            {"com/mojang/authlib/GameProfile", "Profile"},
            {"net/minecraft/commands/arguments/MessageArgument", "Message"},
            {original.name + "$ChatMessageRecord", "Record"}
        };
        for (String[] pair : types) names.put(pair[0], "ChatboxTransformCheck$" + pair[1]);
        for (String name : List.of("com/mojang/brigadier/Command", "net/minecraft/resources/ResourceKey", "net/minecraft/world/phys/Vec3")) names.put(name, "java/lang/Object");
        ClassWriter writer = new ClassWriter(ClassWriter.COMPUTE_FRAMES | ClassWriter.COMPUTE_MAXS);
        writer.visit(Opcodes.V21, Opcodes.ACC_PUBLIC, "TestChatbox", null, "java/lang/Object", null);
        MethodNode copy = new MethodNode(method.access, method.name, method.desc, null, null);
        method.accept(copy);
        for (AbstractInsnNode n : copy.instructions.toArray()) if (n instanceof FrameNode) copy.instructions.remove(n);
        Remapper remap = new SimpleRemapper(names);
        copy.accept(new MethodRemapper(writer.visitMethod(copy.access, copy.name, remap.mapMethodDesc(copy.desc), null, null), remap));
        writer.visitEnd();
        return new Loader().define(writer.toByteArray());
    }
    static void check(boolean value) { if (!value) throw new AssertionError(); }
}
