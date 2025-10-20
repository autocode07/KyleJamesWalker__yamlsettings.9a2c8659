"""Helper functions

"""
# -*- coding: utf-8 -*-
from __future__ import print_function

import os

from yamlsettings import yamldict
from yamlsettings.extensions import registry


def save(yaml_dict, filepath):
    '''
    Save YAML settings to the specified file path.
    '''
    yamldict.dump(yaml_dict, open(filepath, 'w'), default_flow_style=False)


def save_all(yaml_dicts, filepath):
    '''
    Save *all* YAML settings to the specified file path.
    '''
    yamldict.dump_all(yaml_dicts, open(filepath, 'w'),
                      default_flow_style=False)


def update_from_file(yaml_dict, filepaths):
    '''
    Override YAML settings with loaded values from filepaths.

        - File paths in the list gets the priority by their orders of the list.
    '''
    # load YAML settings with only fields in yaml_dict
    yaml_dict.update(registry.load(filepaths, list(yaml_dict)))


def update_from_env(yaml_dict, prefix=None):
    '''
    Override YAML settings with values from the environment variables.

        - The letter '_' is delimit the hierarchy of the YAML settings such
          that the value of 'config.databases.local' will be overridden
          by CONFIG_DATABASES_LOCAL.
    '''
    prefix = prefix or ""

    def _set_env_var(path, node):
        env_path = "{0}{1}{2}".format(
            prefix.upper(),
            '_' if prefix else '',
            '_'.join([str(key).replace('-', '_').upper() for key in path])
        )
        env_val = os.environ.get(env_path, None)
        if env_val is not None:
            # convert the value to a YAML-defined type
            env_dict = yamldict.load('val: {0}'.format(env_val))
            return env_dict.val
        else:
            return None

    # traverse yaml_dict with the callback function
    yaml_dict.traverse(_set_env_var)


class YamlSettings(object):
    """Deprecated: Old helper class to load settings in a opinionated way.

    It's recommended to write or use an opinionated extension now.

    """
    def __init__(self, default_settings, override_settings, override_envs=True,
        default_section=None, cur_section=None, param_callback=None,
        override_required=False, envs_override_defaults_only=False,
        single_section_load=False):
        """TODO: Implement this function"""
        self.default_settings = default_settings
        self.override_settings = override_settings
        self.override_envs = override_envs
        self.default_section = default_section
        self.cur_section = cur_section
        self.param_callback = param_callback
        self.override_required = override_required
        self.envs_override_defaults_only = envs_override_defaults_only
        self.single_section_load = single_section_load
    
        # Load default settings
        if isinstance(default_settings, str):
            self.settings = registry.load([default_settings])
        elif isinstance(default_settings, list):
            self.settings = registry.load(default_settings)
        else:
            self.settings = default_settings
    
        # Load and merge override settings
        if override_settings:
            if isinstance(override_settings, str):
                override_data = registry.load([override_settings])
            elif isinstance(override_settings, list):
                override_data = registry.load(override_settings)
            else:
                override_data = override_settings
        
            if override_data:
                self.settings.update(override_data)
    
        # Handle environment variable overrides
        if override_envs:
            if envs_override_defaults_only:
                # Only override if we have default settings loaded
                if default_settings:
                    update_from_env(self.settings)
            else:
                update_from_env(self.settings)
    
        # Apply parameter callback if provided
        if param_callback:
            param_callback(self.settings)

    def get_settings(self, section_name=None):
        if section_name is None:
            section_name = self.cur_section

        if section_name is None:
            return self.settings
        else:
            return self.settings[section_name]
