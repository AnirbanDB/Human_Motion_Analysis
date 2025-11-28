# Contributing to Human Motion Analysis

Thank you for considering contributing to this project!

## How to Contribute

### Reporting Issues

If you find a bug or have a feature request:

1. **Check existing issues** to avoid duplicates
2. **Create a new issue** with a clear title and description
3. **Include details**:
   - Steps to reproduce (for bugs)
   - Expected vs actual behavior
   - Your environment (OS, Python version, etc.)
   - Sample video characteristics if relevant

### Submitting Code

1. **Fork the repository**
   ```bash
   git clone https://github.com/yourusername/human-motion-analysis.git
   cd human-motion-analysis
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Install development dependencies**
   ```bash
   pip install -r requirements.txt
   # Install additional dev tools
   pip install pytest black flake8
   ```

4. **Make your changes**
   - Write clear, commented code
   - Follow PEP 8 style guidelines
   - Add docstrings to functions and classes
   - Update documentation if needed

5. **Test your changes**
   ```bash
   # Run the test suite
   python test_auto_height.py
   
   # Test with sample videos
   python motion_analyzer.py --input input.mp4
   ```

6. **Format your code**
   ```bash
   black motion_analyzer.py
   flake8 motion_analyzer.py
   ```

7. **Commit your changes**
   ```bash
   git add .
   git commit -m "Add: Brief description of your changes"
   ```
   
   Use conventional commit messages:
   - `Add:` for new features
   - `Fix:` for bug fixes
   - `Docs:` for documentation
   - `Refactor:` for code improvements
   - `Test:` for testing changes

8. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

9. **Create a Pull Request**
   - Go to the original repository
   - Click "New Pull Request"
   - Select your branch
   - Describe your changes clearly
   - Link any related issues

## Development Guidelines

### Code Style

- Follow **PEP 8** Python style guidelines
- Use **type hints** where appropriate
- Write **docstrings** for all public functions and classes
- Keep functions focused and under 50 lines when possible
- Use meaningful variable names

### Documentation

- Update `README.md` for new features
- Add inline comments for complex logic
- Include usage examples for new functionality
- Update docstrings when changing function behavior

### Testing

- Test with various video formats and resolutions
- Verify accuracy on different walking speeds
- Check edge cases (occlusions, poor lighting, etc.)
- Ensure backward compatibility

### What to Contribute

#### Feature Ideas

- **Multi-person tracking**: Analyze multiple subjects simultaneously
- **Real-time processing**: Live camera feed analysis
- **Additional metrics**: Joint angles, stride length, etc.
- **Export formats**: JSON, XML, database integration
- **GUI interface**: Desktop or web-based interface
- **Performance optimization**: GPU acceleration, parallel processing

#### Documentation Improvements

- Tutorial videos or GIFs
- More usage examples
- Troubleshooting guides
- API documentation
- Jupyter notebook examples

#### Bug Fixes

- Performance issues
- Compatibility problems
- Edge case handling
- Error message improvements

## Code Review Process

1. Maintainers will review your PR within 3-5 business days
2. Address any requested changes
3. Once approved, your PR will be merged
4. Your contribution will be credited in the release notes

## Community Guidelines

- Be respectful and constructive
- Welcome newcomers and help them learn
- Focus on the code, not the person
- Assume good intentions
- Credit others' work appropriately

## Questions?

Feel free to:
- Open an issue for questions
- Start a discussion in the repository
- Reach out to maintainers

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

**Thank you for making this project better!**
