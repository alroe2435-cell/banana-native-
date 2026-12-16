import os
import re

def patch_cpp_files(root_dir):
    patched_count = 0
    for subdir, _, files in os.walk(root_dir):
        for file in files:
            if file.endswith(('.cpp', '.cc', '.c', '.h', '.hpp')):
                filepath = os.path.join(subdir, file)
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()

                original = content

                # 1. Disable strict Mesh Shader / Task Shader requirements that crash Mali
                content = re.sub(
                    r'(meshShaderFeatures\.[a-zA-Z0-9_]+\s*=\s*)VK_TRUE',
                    r'\1VK_FALSE',
                    content
                )

                # 2. Force standard RGBA8 Swapchain format compatible with all Mali & Exynos GPUs
                content = content.replace(
                    'VK_FORMAT_B8G8R8A8_SRGB',
                    'VK_FORMAT_R8G8B8A8_UNORM'
                )

                # 3. Disable external host memory / placed map flags if missing on Mali
                content = content.replace(
                    'VK_EXTERNAL_MEMORY_HANDLE_TYPE_HOST_ALLOCATION_BIT_EXT',
                    '0'
                )

                # 4. Prevent hard abort/asserts on missing Vulkan features
                content = re.sub(
                    r'assert\s*\(\s*.*vkGetDeviceProcAddr.*\);',
                    '// patched assert for Mali/Exynos compatibility',
                    content
                )

                if content != original:
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(content)
                    patched_count += 1
                    print(f"Patched: {filepath}")

    print(f"Total files patched for Exynos/Mali: {patched_count}")

if __name__ == "__main__":
    patch_cpp_files(".")
