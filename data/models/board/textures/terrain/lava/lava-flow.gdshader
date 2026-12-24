// Molten lava: a preview for Godot only. MegaMek renders this material with its own shaders
// (terrain-magma.glsl and magma-flow.glsl), which add the board's flow, banks and cooling skin. This shader
// declares the material's parameters (their names, colour spaces and defaults are what the game reads) and shows
// its maps as a static surface.
shader_type spatial;

uniform vec4 albedo : source_color = vec4(1.0);
uniform sampler2D texture_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D texture_roughness : hint_roughness_r, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float roughness : hint_range(0.0, 1.0) = 1.0;
uniform float metallic : hint_range(0.0, 1.0) = 0.0;
uniform sampler2D texture_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float normal_scale : hint_range(-16.0, 16.0) = 1.0;
// Height, white highest. heightmap_scale is the relief depth in UV, times 100, as in StandardMaterial3D.
uniform sampler2D texture_heightmap : hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float heightmap_scale = 5.0;
// Original emission map. emission_power turns it into linear radiance; emission_tint and emission_energy scale it.
uniform sampler2D texture_emission : hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float emission_power : hint_range(0.1, 5.0) = 1.0;
uniform vec4 emission_tint : source_color = vec4(1.0);
uniform float emission_energy = 1.0;
// Exposed melt (linear, 0 to 1): where the melt shows through its cooling skin, which alone reflects light.
// The game reads its red channel raised to mask_power.
uniform sampler2D texture_coverage : hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float mask_power : hint_range(0.1, 5.0) = 1.0;

void fragment() {
	float exposed = smoothstep(0.28, 0.56, pow(texture(texture_coverage, UV).r, mask_power));
	ALBEDO = albedo.rgb * texture(texture_albedo, UV).rgb * (1.0 - exposed);
	ROUGHNESS = roughness * texture(texture_roughness, UV).r;
	METALLIC = metallic;
	NORMAL_MAP = texture(texture_normal, UV).rgb;
	NORMAL_MAP_DEPTH = normal_scale;
	EMISSION = pow(texture(texture_emission, UV).rgb, vec3(emission_power)) * emission_tint.rgb * emission_energy;
}
