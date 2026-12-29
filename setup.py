try:
    from setuptools import setup
except ImportError:
    from distutils.core import setup
setup(
  name = 'browserstack-local',
  packages = ['browserstack'],
  version = '1.2.16',
  description = 'Python bindings for Browserstack Local',
  long_description=open('README.md').read(),
  long_description_content_type='text/markdown',
  author = 'BrowserStack',
  author_email = 'support@browserstack.com',
  url = 'https://github.com/browserstack/browserstack-local-python',
  download_url = 'https://github.com/browserstack/browserstack-local-python/archive/master.zip',
  keywords = ['BrowserStack', 'Local', 'selenium', 'testing'],
  license = 'MIT',
  classifiers = [],
  install_requires=[
        'psutil>=5.6.6',
  ],
)

