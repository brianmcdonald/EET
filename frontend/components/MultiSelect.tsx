
import React from 'react';
import {
  FormControl,
  InputLabel,
  Select as MuiSelect,
  MenuItem,
  FormHelperText,
  Checkbox,
  ListItemText,
  OutlinedInput,
  Chip,
  Box,
} from '@mui/material';

interface SelectOption {
  value: string;
  label: string;
}

interface MultiSelectProps {
  label: string;
  name: string;
  value: string[];
  onChange: (name: string, values: string[]) => void;
  options: SelectOption[];
  required?: boolean;
  error?: string;
}

const MultiSelect: React.FC<MultiSelectProps> = ({
  label,
  name,
  value,
  onChange,
  options,
  required = false,
  error,
}) => {
  const handleChange = (event: any) => {
    const selectedValues = event.target.value as string[];
    onChange(name, selectedValues);
  };

  return (
    <FormControl fullWidth error={!!error} required={required} variant="outlined" size="medium">
      <InputLabel id={`${name}-label`}>{label}</InputLabel>
      <MuiSelect
        labelId={`${name}-label`}
        id={name}
        name={name}
        multiple
        value={value}
        onChange={handleChange}
        input={<OutlinedInput label={label} />}
        renderValue={(selected) => (
          <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
            {(selected as string[]).map((val) => {
              const option = options.find((opt) => opt.value === val);
              return (
                <Chip key={val} label={option?.label || val} size="small" />
              );
            })}
          </Box>
        )}
        MenuProps={{
          PaperProps: {
            style: {
              maxHeight: 400,
            },
          },
        }}
      >
        {options.map((option) => (
          <MenuItem key={option.value} value={option.value}>
            <Checkbox checked={value.indexOf(option.value) > -1} />
            <ListItemText primary={option.label} />
          </MenuItem>
        ))}
      </MuiSelect>
      {error && <FormHelperText>{error}</FormHelperText>}
    </FormControl>
  );
};

export default MultiSelect;
