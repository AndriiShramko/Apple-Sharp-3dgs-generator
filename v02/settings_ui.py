"""
Settings UI module for SHARP 3DGS Generator.
Copyright 2025 ANDRII SHRAMKO

Provides UI components for all SHARP model settings.
"""

import flet as ft
from typing import Callable, Dict, Any
from settings import SharpSettings


class SettingsUI:
    """UI components for settings dialog."""
    
    def __init__(self, settings: SharpSettings, on_save: Callable = None):
        """Initialize settings UI."""
        self.settings = settings
        self.on_save = on_save
        self.controls: Dict[str, ft.Control] = {}
        self.callbacks: Dict[str, Callable] = {}
        self.tab_buttons: list = []
        self.current_content: ft.Container = None
    
    def create_dialog(self, page: ft.Page) -> ft.AlertDialog:
        """Create settings dialog with all controls."""
        print("create_dialog called")
        try:
            print("Creating full settings dialog with tabs...")
            
            # Create tab contents
            tab_contents = [
                ("General", self._create_general_tab()),
                ("Initializer", self._create_initializer_tab()),
                ("Gaussian Decoder", self._create_gaussian_decoder_tab()),
                ("Predictor", self._create_predictor_tab()),
                ("Delta Factors", self._create_delta_factors_tab()),
                ("Advanced", self._create_advanced_tab()),
            ]
            
            # Create tab buttons
            self.tab_buttons = []
            for idx, (tab_name, _) in enumerate(tab_contents):
                btn = ft.TextButton(
                    content=ft.Text(tab_name),
                    on_click=lambda e, i=idx: self._switch_tab(i, tab_contents, page),
                )
                if idx == 0:
                    btn.style = ft.ButtonStyle(color=ft.Colors.BLUE_400)
                else:
                    btn.style = ft.ButtonStyle(color=ft.Colors.GREY_400)
                self.tab_buttons.append(btn)
            
            # Create tab header row
            tab_header = ft.Row(
                controls=self.tab_buttons,
                spacing=5,
            )
            
            # Create content container (starts with first tab)
            self.current_content = ft.Container(
                content=tab_contents[0][1],
                width=700,
                height=500,
            )
            
            # Create main content column
            main_content = ft.Column(
                controls=[
                    tab_header,
                    ft.Divider(height=10),
                    self.current_content,
                ],
                spacing=10,
            )
            
            # Create dialog with scrollable content
            dialog = ft.AlertDialog(
                title=ft.Text("SHARP Quality Settings", size=20, weight=ft.FontWeight.BOLD),
                content=ft.Container(
                    content=main_content,
                    width=720,
                    height=600,
                ),
                actions=[
                    ft.TextButton(
                        content=ft.Text("Reset to Defaults"),
                        on_click=lambda e: self._reset_to_defaults(page),
                    ),
                    ft.TextButton(
                        content=ft.Text("Save"),
                        on_click=lambda e: self._save_settings(page),
                    ),
                    ft.TextButton(
                        content=ft.Text("Close"),
                        on_click=lambda e: self._close_dialog(page),
                    ),
                ],
                modal=True,
            )
            print(f"Dialog created successfully: {dialog is not None}")
            return dialog
        except Exception as e:
            import traceback
            error_msg = f"ERROR creating dialog: {e}"
            print(error_msg)
            traceback.print_exc()
            # Return simple error dialog
            return ft.AlertDialog(
                title=ft.Text("Error"),
                content=ft.Text(f"Failed to create settings dialog: {str(e)}"),
                actions=[
                    ft.TextButton(
                        content=ft.Text("Close"),
                        on_click=lambda e: self._close_dialog(page),
                    ),
                ],
            )
    
    def _create_general_tab(self) -> ft.Container:
        """Create general settings tab."""
        controls = []
        
        # Device selection
        device_dropdown = ft.Dropdown(
            value=self.settings.get("device"),
            options=[
                ft.dropdown.Option("default", "Auto (Recommended)"),
                ft.dropdown.Option("cuda", "CUDA (GPU)"),
                ft.dropdown.Option("cpu", "CPU"),
                ft.dropdown.Option("mps", "MPS (Apple Silicon)"),
            ],
            width=300,
        )
        device_dropdown.on_change = lambda e: self.settings.set("device", e.control.value)
        self.controls["device"] = device_dropdown
        controls.append(ft.Row([
            ft.Text("Device:", width=200, size=14, weight=ft.FontWeight.BOLD),
            device_dropdown,
        ]))
        
        controls.append(ft.Divider(height=20))
        
        # Processing Resolution (Quality Setting)
        processing_res_value = self.settings.get("processing_resolution", 1536)
        processing_res_text = ft.TextField(
            label="Processing Resolution",
            value=str(processing_res_value),
            width=200,
            suffix=ft.Text("px"),
            hint_text="1536-6144",
            tooltip="Model uses 384-patch encoding. Safe values: 1536, 1920, 2304, 3072, 3840, 4608, 6144.\nHigher = better quality but exponentially more memory.\nMaximum: 6144 (requires 16GB+ VRAM)",
        )
        processing_res_text.on_change = lambda e: self._update_processing_resolution(e.control.value)
        self.controls["processing_resolution"] = processing_res_text
        
        processing_res_warning = ft.Text(
            "⚠ High resolutions (>3072) require significant VRAM. Maximum safe: 6144px. Use with caution!",
            size=11,
            color=ft.Colors.ORANGE_400,
            visible=processing_res_value > 3072,
        )
        self.controls["processing_resolution_warning"] = processing_res_warning
        
        controls.append(ft.Row([
            ft.Text("Processing Resolution:", width=200, size=14, weight=ft.FontWeight.BOLD),
            processing_res_text,
        ]))
        controls.append(processing_res_warning)
        
        controls.append(ft.Divider(height=20))
        
        # Output settings
        convert_checkbox = ft.Checkbox(
            label="Auto convert to standard PLY format",
            value=self.settings.get("auto_convert_to_standard"),
        )
        convert_checkbox.on_change = lambda e: self.settings.set("auto_convert_to_standard", e.control.value)
        self.controls["auto_convert_to_standard"] = convert_checkbox
        controls.append(convert_checkbox)
        
        return ft.Container(
            content=ft.Column(
                controls=controls,
                scroll=ft.ScrollMode.AUTO,
                spacing=10,
            ),
            padding=20,
        )
    
    def _create_initializer_tab(self) -> ft.Container:
        """Create initializer settings tab."""
        controls = []
        
        # Stride
        stride_slider = self._create_slider(
            "initializer_stride",
            "Stride:",
            1, 4, 3, "{value}",
        )
        controls.append(stride_slider)
        
        # Number of layers
        layers_slider = self._create_slider(
            "initializer_num_layers",
            "Number of Layers:",
            1, 4, 3, "{value}",
        )
        controls.append(layers_slider)
        
        # Scale factor
        scale_slider = self._create_slider(
            "initializer_scale_factor",
            "Scale Factor:",
            0.5, 2.0, 15, "{value:.2f}",
        )
        controls.append(scale_slider)
        
        # Disparity factor
        disparity_slider = self._create_slider(
            "initializer_disparity_factor",
            "Disparity Factor:",
            0.1, 2.0, 19, "{value:.2f}",
        )
        controls.append(disparity_slider)
        
        # Base depth
        base_depth_slider = self._create_slider(
            "initializer_base_depth",
            "Base Depth:",
            1.0, 50.0, 49, "{value:.1f}",
        )
        controls.append(base_depth_slider)
        
        controls.append(ft.Divider(height=10))
        
        # Color option
        color_option = ft.Dropdown(
            value=self.settings.get("initializer_color_option"),
            options=[
                ft.dropdown.Option("none", "None (Gray)"),
                ft.dropdown.Option("first_layer", "First Layer Only"),
                ft.dropdown.Option("all_layers", "All Layers"),
            ],
            width=300,
        )
        color_option.on_change = lambda e: self.settings.set("initializer_color_option", e.control.value)
        self.controls["initializer_color_option"] = color_option
        controls.append(ft.Row([
            ft.Text("Color Option:", width=200, size=14, weight=ft.FontWeight.BOLD),
            color_option,
        ]))
        
        # Depth options
        first_depth_option = ft.Dropdown(
            value=self.settings.get("initializer_first_layer_depth_option"),
            options=[
                ft.dropdown.Option("surface_min", "Surface Min"),
                ft.dropdown.Option("surface_max", "Surface Max"),
                ft.dropdown.Option("base_depth", "Base Depth"),
                ft.dropdown.Option("linear_disparity", "Linear Disparity"),
            ],
            width=300,
        )
        first_depth_option.on_change = lambda e: self.settings.set("initializer_first_layer_depth_option", e.control.value)
        self.controls["initializer_first_layer_depth_option"] = first_depth_option
        controls.append(ft.Row([
            ft.Text("First Layer Depth:", width=200, size=14, weight=ft.FontWeight.BOLD),
            first_depth_option,
        ]))
        
        rest_depth_option = ft.Dropdown(
            value=self.settings.get("initializer_rest_layer_depth_option"),
            options=[
                ft.dropdown.Option("surface_min", "Surface Min"),
                ft.dropdown.Option("surface_max", "Surface Max"),
                ft.dropdown.Option("base_depth", "Base Depth"),
                ft.dropdown.Option("linear_disparity", "Linear Disparity"),
            ],
            width=300,
        )
        rest_depth_option.on_change = lambda e: self.settings.set("initializer_rest_layer_depth_option", e.control.value)
        self.controls["initializer_rest_layer_depth_option"] = rest_depth_option
        controls.append(ft.Row([
            ft.Text("Rest Layers Depth:", width=200, size=14, weight=ft.FontWeight.BOLD),
            rest_depth_option,
        ]))
        
        controls.append(ft.Divider(height=10))
        
        # Boolean options
        normalize_checkbox = ft.Checkbox(
            label="Normalize Depth",
            value=self.settings.get("initializer_normalize_depth"),
        )
        normalize_checkbox.on_change = lambda e: self.settings.set("initializer_normalize_depth", e.control.value)
        self.controls["initializer_normalize_depth"] = normalize_checkbox
        controls.append(normalize_checkbox)
        
        return ft.Container(
            content=ft.Column(
                controls=controls,
                scroll=ft.ScrollMode.AUTO,
                spacing=10,
            ),
            padding=20,
        )
    
    def _create_gaussian_decoder_tab(self) -> ft.Container:
        """Create gaussian decoder settings tab."""
        controls = []
        
        # Stride
        stride_slider = self._create_slider(
            "gaussian_decoder_stride",
            "Stride:",
            1, 4, 3, "{value}",
        )
        controls.append(stride_slider)
        
        # Norm num groups
        norm_groups_slider = self._create_slider(
            "gaussian_decoder_norm_num_groups",
            "Norm Groups:",
            1, 16, 15, "{value}",
        )
        controls.append(norm_groups_slider)
        
        controls.append(ft.Divider(height=10))
        
        # Norm type
        norm_type = ft.Dropdown(
            value=self.settings.get("gaussian_decoder_norm_type"),
            options=[
                ft.dropdown.Option("group_norm", "Group Norm"),
                ft.dropdown.Option("layer_norm", "Layer Norm"),
            ],
            width=300,
        )
        norm_type.on_change = lambda e: self.settings.set("gaussian_decoder_norm_type", e.control.value)
        self.controls["gaussian_decoder_norm_type"] = norm_type
        controls.append(ft.Row([
            ft.Text("Norm Type:", width=200, size=14, weight=ft.FontWeight.BOLD),
            norm_type,
        ]))
        
        # Image encoder type
        encoder_type = ft.Dropdown(
            value=self.settings.get("gaussian_decoder_image_encoder_type"),
            options=[
                ft.dropdown.Option("skip_conv", "Skip Conv"),
                ft.dropdown.Option("skip_conv_kernel2", "Skip Conv Kernel2"),
            ],
            width=300,
        )
        encoder_type.on_change = lambda e: self.settings.set("gaussian_decoder_image_encoder_type", e.control.value)
        self.controls["gaussian_decoder_image_encoder_type"] = encoder_type
        controls.append(ft.Row([
            ft.Text("Image Encoder Type:", width=200, size=14, weight=ft.FontWeight.BOLD),
            encoder_type,
        ]))
        
        # Upsampling mode
        upsampling_mode = ft.Dropdown(
            value=self.settings.get("gaussian_decoder_upsampling_mode"),
            options=[
                ft.dropdown.Option("transposed_conv", "Transposed Conv"),
                ft.dropdown.Option("bilinear", "Bilinear"),
            ],
            width=300,
        )
        upsampling_mode.on_change = lambda e: self.settings.set("gaussian_decoder_upsampling_mode", e.control.value)
        self.controls["gaussian_decoder_upsampling_mode"] = upsampling_mode
        controls.append(ft.Row([
            ft.Text("Upsampling Mode:", width=200, size=14, weight=ft.FontWeight.BOLD),
            upsampling_mode,
        ]))
        
        controls.append(ft.Divider(height=10))
        
        # Boolean options
        use_depth_checkbox = ft.Checkbox(
            label="Use Depth Input",
            value=self.settings.get("gaussian_decoder_use_depth_input"),
        )
        use_depth_checkbox.on_change = lambda e: self.settings.set("gaussian_decoder_use_depth_input", e.control.value)
        self.controls["gaussian_decoder_use_depth_input"] = use_depth_checkbox
        controls.append(use_depth_checkbox)
        
        grad_checkpointing_checkbox = ft.Checkbox(
            label="Gradient Checkpointing",
            value=self.settings.get("gaussian_decoder_grad_checkpointing"),
        )
        grad_checkpointing_checkbox.on_change = lambda e: self.settings.set("gaussian_decoder_grad_checkpointing", e.control.value)
        self.controls["gaussian_decoder_grad_checkpointing"] = grad_checkpointing_checkbox
        controls.append(grad_checkpointing_checkbox)
        
        return ft.Container(
            content=ft.Column(
                controls=controls,
                scroll=ft.ScrollMode.AUTO,
                spacing=10,
            ),
            padding=20,
        )
    
    def _create_predictor_tab(self) -> ft.Container:
        """Create predictor settings tab."""
        controls = []
        
        # Scale settings
        max_scale_slider = self._create_slider(
            "max_scale",
            "Max Scale:",
            1.0, 20.0, 19, "{value}",
        )
        controls.append(max_scale_slider)
        
        min_scale_slider = self._create_slider(
            "min_scale",
            "Min Scale:",
            0.0, 5.0, 10, "{value:.1f}",
        )
        controls.append(min_scale_slider)
        
        # Low pass filter eps
        low_pass_eps_slider = self._create_slider(
            "low_pass_filter_eps",
            "Low Pass Filter Eps:",
            0.001, 0.1, 99, "{value:.3f}",
        )
        controls.append(low_pass_eps_slider)
        
        controls.append(ft.Divider(height=10))
        
        # Color space
        color_space = ft.Dropdown(
            value=self.settings.get("color_space"),
            options=[
                ft.dropdown.Option("linearRGB", "Linear RGB"),
                ft.dropdown.Option("sRGB", "sRGB"),
            ],
            width=300,
        )
        color_space.on_change = lambda e: self.settings.set("color_space", e.control.value)
        self.controls["color_space"] = color_space
        controls.append(ft.Row([
            ft.Text("Color Space:", width=200, size=14, weight=ft.FontWeight.BOLD),
            color_space,
        ]))
        
        # Activation types
        color_activation = ft.Dropdown(
            value=self.settings.get("color_activation_type"),
            options=[
                ft.dropdown.Option("sigmoid", "Sigmoid"),
                ft.dropdown.Option("exp", "Exp"),
            ],
            width=300,
        )
        color_activation.on_change = lambda e: self.settings.set("color_activation_type", e.control.value)
        self.controls["color_activation_type"] = color_activation
        controls.append(ft.Row([
            ft.Text("Color Activation:", width=200, size=14, weight=ft.FontWeight.BOLD),
            color_activation,
        ]))
        
        opacity_activation = ft.Dropdown(
            value=self.settings.get("opacity_activation_type"),
            options=[
                ft.dropdown.Option("sigmoid", "Sigmoid"),
                ft.dropdown.Option("exp", "Exp"),
            ],
            width=300,
        )
        opacity_activation.on_change = lambda e: self.settings.set("opacity_activation_type", e.control.value)
        self.controls["opacity_activation_type"] = opacity_activation
        controls.append(ft.Row([
            ft.Text("Opacity Activation:", width=200, size=14, weight=ft.FontWeight.BOLD),
            opacity_activation,
        ]))
        
        # Norm settings
        norm_type = ft.Dropdown(
            value=self.settings.get("norm_type"),
            options=[
                ft.dropdown.Option("group_norm", "Group Norm"),
                ft.dropdown.Option("layer_norm", "Layer Norm"),
            ],
            width=300,
        )
        norm_type.on_change = lambda e: self.settings.set("norm_type", e.control.value)
        self.controls["norm_type"] = norm_type
        controls.append(ft.Row([
            ft.Text("Norm Type:", width=200, size=14, weight=ft.FontWeight.BOLD),
            norm_type,
        ]))
        
        norm_groups_slider = self._create_slider(
            "norm_num_groups",
            "Norm Groups:",
            1, 16, 15, "{value}",
        )
        controls.append(norm_groups_slider)
        
        # Monodepth layers
        monodepth_layers_slider = self._create_slider(
            "num_monodepth_layers",
            "Monodepth Layers:",
            1, 4, 3, "{value}",
        )
        controls.append(monodepth_layers_slider)
        
        controls.append(ft.Divider(height=10))
        
        # Boolean options
        use_predicted_mean_checkbox = ft.Checkbox(
            label="Use Predicted Mean",
            value=self.settings.get("use_predicted_mean"),
        )
        use_predicted_mean_checkbox.on_change = lambda e: self.settings.set("use_predicted_mean", e.control.value)
        self.controls["use_predicted_mean"] = use_predicted_mean_checkbox
        controls.append(use_predicted_mean_checkbox)
        
        sorting_monodepth_checkbox = ft.Checkbox(
            label="Sorting Monodepth",
            value=self.settings.get("sorting_monodepth"),
        )
        sorting_monodepth_checkbox.on_change = lambda e: self.settings.set("sorting_monodepth", e.control.value)
        self.controls["sorting_monodepth"] = sorting_monodepth_checkbox
        controls.append(sorting_monodepth_checkbox)
        
        base_scale_checkbox = ft.Checkbox(
            label="Base Scale on Predicted Mean",
            value=self.settings.get("base_scale_on_predicted_mean"),
        )
        base_scale_checkbox.on_change = lambda e: self.settings.set("base_scale_on_predicted_mean", e.control.value)
        self.controls["base_scale_on_predicted_mean"] = base_scale_checkbox
        controls.append(base_scale_checkbox)
        
        return ft.Container(
            content=ft.Column(
                controls=controls,
                scroll=ft.ScrollMode.AUTO,
                spacing=10,
            ),
            padding=20,
        )
    
    def _create_delta_factors_tab(self) -> ft.Container:
        """Create delta factors settings tab."""
        controls = []
        
        # All delta factors
        delta_factors = [
            ("delta_factor_xy", "XY Factor:", 0.0001, 0.01, 99),
            ("delta_factor_z", "Z Factor:", 0.0001, 0.01, 99),
            ("delta_factor_color", "Color Factor:", 0.01, 1.0, 99),
            ("delta_factor_opacity", "Opacity Factor:", 0.1, 2.0, 19),
            ("delta_factor_scale", "Scale Factor:", 0.1, 2.0, 19),
            ("delta_factor_quaternion", "Quaternion Factor:", 0.1, 2.0, 19),
        ]
        
        for key, label, min_val, max_val, divisions in delta_factors:
            slider = self._create_slider(
                key,
                label,
                min_val, max_val, divisions, "{value:.4f}",
            )
            controls.append(slider)
        
        return ft.Container(
            content=ft.Column(
                controls=controls,
                scroll=ft.ScrollMode.AUTO,
                spacing=10,
            ),
            padding=20,
        )
    
    def _create_advanced_tab(self) -> ft.Container:
        """Create advanced settings tab."""
        controls = []
        
        controls.append(ft.Text("Alignment Parameters", size=16, weight=ft.FontWeight.BOLD))
        
        alignment_kernel_slider = self._create_slider(
            "alignment_kernel_size",
            "Kernel Size:",
            4, 32, 7, "{value}",
        )
        controls.append(alignment_kernel_slider)
        
        alignment_steps_slider = self._create_slider(
            "alignment_steps",
            "Steps:",
            1, 8, 7, "{value}",
        )
        controls.append(alignment_steps_slider)
        
        alignment_base_width_slider = self._create_slider(
            "alignment_base_width",
            "Base Width:",
            8, 32, 6, "{value}",
        )
        controls.append(alignment_base_width_slider)
        
        controls.append(ft.Divider(height=20))
        controls.append(ft.Text("Monodepth Parameters", size=16, weight=ft.FontWeight.BOLD))
        
        # Monodepth checkboxes
        monodepth_bools = [
            "monodepth_unfreeze_patch_encoder",
            "monodepth_unfreeze_image_encoder",
            "monodepth_unfreeze_decoder",
            "monodepth_unfreeze_head",
            "monodepth_unfreeze_norm_layers",
            "monodepth_grad_checkpointing",
            "monodepth_use_patch_overlap",
        ]
        
        for key in monodepth_bools:
            checkbox = ft.Checkbox(
                label=key.replace("monodepth_", "").replace("_", " ").title(),
                value=self.settings.get(key),
            )
            checkbox.on_change = lambda e, k=key: self.settings.set(k, e.control.value)
            self.controls[key] = checkbox
            controls.append(checkbox)
        
        controls.append(ft.Divider(height=20))
        controls.append(ft.Text("Monodepth Adaptor", size=16, weight=ft.FontWeight.BOLD))
        
        adaptor_encoder_checkbox = ft.Checkbox(
            label="Encoder Features",
            value=self.settings.get("monodepth_adaptor_encoder_features"),
        )
        adaptor_encoder_checkbox.on_change = lambda e: self.settings.set("monodepth_adaptor_encoder_features", e.control.value)
        self.controls["monodepth_adaptor_encoder_features"] = adaptor_encoder_checkbox
        controls.append(adaptor_encoder_checkbox)
        
        adaptor_decoder_checkbox = ft.Checkbox(
            label="Decoder Features",
            value=self.settings.get("monodepth_adaptor_decoder_features"),
        )
        adaptor_decoder_checkbox.on_change = lambda e: self.settings.set("monodepth_adaptor_decoder_features", e.control.value)
        self.controls["monodepth_adaptor_decoder_features"] = adaptor_decoder_checkbox
        controls.append(adaptor_decoder_checkbox)
        
        return ft.Container(
            content=ft.Column(
                controls=controls,
                scroll=ft.ScrollMode.AUTO,
                spacing=10,
            ),
            padding=20,
        )
    
    def _create_slider(
        self,
        key: str,
        label: str,
        min_val: float,
        max_val: float,
        divisions: int,
        label_format: str,
    ) -> ft.Row:
        """Create a slider control."""
        slider = ft.Slider(
            value=self.settings.get(key),
            min=min_val,
            max=max_val,
            divisions=divisions,
            label=label_format,
        )
        
        def update_setting(e):
            self.settings.set(key, e.control.value)
        
        slider.on_change = update_setting
        self.controls[key] = slider
        
        return ft.Row([
            ft.Text(label, width=200, size=14, weight=ft.FontWeight.BOLD),
            slider,
        ])
    
    def _reset_to_defaults(self, page: ft.Page):
        """Reset all settings to defaults."""
        self.settings.reset_to_defaults()
        # Recreate dialog with new defaults
        new_dialog = self.create_dialog(page)
        page.show_dialog(new_dialog)
    
    def _update_processing_resolution(self, value: str):
        """Update processing resolution with validation."""
        try:
            res = int(float(value))
            # Clamp to valid range (model uses 384-patch encoding, max tested ~6144)
            res = max(512, min(6144, res))
            # Warn if not a multiple of 384 (may cause issues)
            if res % 384 != 0:
                print(f"Warning: Resolution {res} is not a multiple of 384. Recommended: {((res // 384) + 1) * 384}")
            self.settings.set("processing_resolution", res)
            
            # Update warning visibility
            if "processing_resolution_warning" in self.controls:
                self.controls["processing_resolution_warning"].visible = res > 3072
            
            # Update text field if value was clamped
            if "processing_resolution" in self.controls:
                self.controls["processing_resolution"].value = str(res)
        except (ValueError, TypeError):
            # Invalid input, reset to current value
            if "processing_resolution" in self.controls:
                self.controls["processing_resolution"].value = str(self.settings.get("processing_resolution", 1536))
    
    def _save_settings(self, page: ft.Page):
        """Save settings."""
        print("\n" + "=" * 70)
        print("SAVING SETTINGS...")
        print("=" * 70)
        
        # First, update all controls' values from UI to settings
        print("Updating settings from UI controls...")
        for key, control in self.controls.items():
            try:
                if isinstance(control, ft.Slider):
                    value = control.value
                    self.settings.set(key, value)
                    print(f"  {key} = {value} (from Slider)")
                elif isinstance(control, ft.Dropdown):
                    value = control.value
                    self.settings.set(key, value)
                    print(f"  {key} = {value} (from Dropdown)")
                elif isinstance(control, ft.Checkbox):
                    value = control.value
                    self.settings.set(key, value)
                    print(f"  {key} = {value} (from Checkbox)")
                elif isinstance(control, ft.TextField):
                    value = control.value
                    try:
                        # For processing_resolution, validate and convert to int
                        if key == "processing_resolution":
                            res = int(float(value))
                            # Clamp to safe range (model uses 384-patch encoding)
                            res = max(512, min(6144, res))
                            # Round to nearest multiple of 384 for compatibility
                            safe_res = round(res / 384) * 384
                            if safe_res != res:
                                print(f"  {key}: {res} -> {safe_res} (rounded to patch-compatible value)")
                                res = safe_res
                            self.settings.set(key, res)
                            print(f"  {key} = {res} (from TextField, validated)")
                        else:
                            self.settings.set(key, value)
                            print(f"  {key} = {value} (from TextField)")
                    except (ValueError, TypeError) as e:
                        print(f"  ERROR: Invalid value for {key}: {value}")
            except Exception as e:
                print(f"  ERROR updating {key}: {e}")
        
        # Save to file
        print(f"\nSaving to file: {self.settings.settings_file}")
        if self.settings.save():
            print("✓ Settings saved successfully!")
            if self.on_save:
                print("Calling on_save callback...")
                self.on_save()
            
            # Show success message
            page.snack_bar = ft.SnackBar(
                content=ft.Text("Settings saved successfully!"),
                bgcolor=ft.Colors.GREEN,
            )
            page.snack_bar.open = True
            page.update()
            
            # Verify file was written
            import time
            time.sleep(0.1)
            if self.settings.settings_file.exists():
                file_size = self.settings.settings_file.stat().st_size
                print(f"✓ File verified: {file_size} bytes")
            else:
                print("✗ ERROR: File was not created!")
        else:
            print("✗ ERROR: Failed to save settings!")
            page.snack_bar = ft.SnackBar(
                content=ft.Text("Error saving settings! Check console for details."),
                bgcolor=ft.Colors.RED,
            )
            page.snack_bar.open = True
            page.update()
        
        print("=" * 70 + "\n")
    
    def _switch_tab(self, index: int, tab_contents: list, page: ft.Page):
        """Switch to a different tab."""
        self.current_content.content = tab_contents[index][1]
        # Update button styles
        for idx, btn in enumerate(self.tab_buttons):
            if idx == index:
                btn.style = ft.ButtonStyle(color=ft.Colors.BLUE_400)
            else:
                btn.style = ft.ButtonStyle(color=ft.Colors.GREY_400)
        page.update()
    
    def _close_dialog(self, page: ft.Page):
        """Close settings dialog."""
        # Use page.pop_dialog() - official Flet method for closing dialogs
        try:
            page.pop_dialog()
        except Exception:
            # Fallback to old method if pop_dialog fails
            if page.dialog:
                page.dialog.open = False
                page.update()

