| Unseen site                       | method                                          |   labels |   acc |   acc_sd |   bal |    f1 |   cov |   cov_sd |   size |   single |   single_acc |
|:----------------------------------|:------------------------------------------------|---------:|------:|---------:|------:|------:|------:|---------:|-------:|---------:|-------------:|
| PTB-XL (Germany)                  | Source only                                     |        0 | 0.682 |  nan     | 0.679 | 0.671 | 0.682 |  nan     |  1.000 |    1.000 |        0.682 |
| PTB-XL (Germany)                  | AdaBN (no labels)                               |        0 | 0.684 |  nan     | 0.691 | 0.677 | 0.684 |  nan     |  1.000 |    1.000 |        0.684 |
| PTB-XL (Germany)                  | Random labels: recalibrate only                 |       10 | 0.682 |    0.000 | 0.679 | 0.671 | 0.890 |    0.049 |  1.983 |    0.331 |        0.680 |
| PTB-XL (Germany)                  | Random labels: case-mix correction              |       10 | 0.678 |    0.010 | 0.679 | 0.669 | 0.878 |    0.053 |  1.865 |    0.354 |        0.749 |
| PTB-XL (Germany)                  | Random labels: head refit                       |       10 | 0.620 |    0.087 | 0.616 | 0.584 | 0.792 |    0.149 |  1.699 |    0.536 |        0.721 |
| PTB-XL (Germany)                  | Random labels: AdaBN + head refit               |       10 | 0.625 |    0.083 | 0.623 | 0.590 | 0.793 |    0.152 |  1.674 |    0.544 |        0.734 |
| PTB-XL (Germany)                  | Entropy-selected labels: head refit             |       10 | 0.423 |    0.000 | 0.531 | 0.369 | 0.423 |    0.000 |  1.000 |    1.000 |        0.423 |
| PTB-XL (Germany)                  | Proposed agent (random labels)                  |       10 | 0.630 |    0.087 | 0.628 | 0.596 | 0.743 |    0.136 |  1.396 |    0.665 |        0.661 |
| PTB-XL (Germany)                  | Proposed agent (half conformal-selected labels) |       10 | 0.677 |    0.009 | 0.680 | 0.668 | 0.677 |    0.009 |  1.000 |    1.000 |        0.677 |
| PTB-XL (Germany)                  | Random labels: recalibrate only                 |       20 | 0.682 |    0.000 | 0.679 | 0.671 | 0.861 |    0.073 |  1.792 |    0.425 |        0.695 |
| PTB-XL (Germany)                  | Random labels: case-mix correction              |       20 | 0.681 |    0.009 | 0.681 | 0.671 | 0.864 |    0.066 |  1.774 |    0.405 |        0.723 |
| PTB-XL (Germany)                  | Random labels: head refit                       |       20 | 0.670 |    0.032 | 0.662 | 0.654 | 0.931 |    0.081 |  2.239 |    0.236 |        0.919 |
| PTB-XL (Germany)                  | Random labels: AdaBN + head refit               |       20 | 0.666 |    0.035 | 0.654 | 0.647 | 0.914 |    0.101 |  2.181 |    0.273 |        0.902 |
| PTB-XL (Germany)                  | Entropy-selected labels: head refit             |       20 | 0.629 |    0.000 | 0.669 | 0.631 | 0.629 |    0.000 |  1.000 |    1.000 |        0.629 |
| PTB-XL (Germany)                  | Proposed agent (random labels)                  |       20 | 0.679 |    0.012 | 0.682 | 0.670 | 0.856 |    0.073 |  1.751 |    0.422 |        0.715 |
| PTB-XL (Germany)                  | Proposed agent (half conformal-selected labels) |       20 | 0.666 |    0.031 | 0.649 | 0.632 | 0.830 |    0.124 |  1.798 |    0.465 |        0.666 |
| PTB-XL (Germany)                  | Random labels: recalibrate only                 |       50 | 0.682 |    0.000 | 0.679 | 0.671 | 0.879 |    0.060 |  1.927 |    0.369 |        0.678 |
| PTB-XL (Germany)                  | Random labels: case-mix correction              |       50 | 0.687 |    0.005 | 0.679 | 0.675 | 0.893 |    0.061 |  1.939 |    0.288 |        0.792 |
| PTB-XL (Germany)                  | Random labels: head refit                       |       50 | 0.705 |    0.020 | 0.679 | 0.683 | 0.900 |    0.044 |  1.650 |    0.474 |        0.864 |
| PTB-XL (Germany)                  | Random labels: AdaBN + head refit               |       50 | 0.701 |    0.023 | 0.676 | 0.679 | 0.898 |    0.036 |  1.637 |    0.474 |        0.857 |
| PTB-XL (Germany)                  | Entropy-selected labels: head refit             |       50 | 0.686 |    0.000 | 0.693 | 0.679 | 0.686 |    0.000 |  1.000 |    1.000 |        0.686 |
| PTB-XL (Germany)                  | Proposed agent (random labels)                  |       50 | 0.701 |    0.023 | 0.676 | 0.679 | 0.898 |    0.036 |  1.637 |    0.474 |        0.857 |
| PTB-XL (Germany)                  | Proposed agent (half conformal-selected labels) |       50 | 0.705 |    0.026 | 0.678 | 0.684 | 0.895 |    0.063 |  1.666 |    0.478 |        0.863 |
| PTB-XL (Germany)                  | Random labels: recalibrate only                 |      100 | 0.682 |    0.000 | 0.679 | 0.671 | 0.915 |    0.026 |  2.206 |    0.217 |        0.636 |
| PTB-XL (Germany)                  | Random labels: case-mix correction              |      100 | 0.685 |    0.006 | 0.669 | 0.670 | 0.933 |    0.031 |  2.089 |    0.192 |        0.867 |
| PTB-XL (Germany)                  | Random labels: head refit                       |      100 | 0.730 |    0.011 | 0.692 | 0.704 | 0.918 |    0.032 |  1.695 |    0.456 |        0.889 |
| PTB-XL (Germany)                  | Random labels: AdaBN + head refit               |      100 | 0.730 |    0.009 | 0.693 | 0.705 | 0.902 |    0.020 |  1.608 |    0.504 |        0.872 |
| PTB-XL (Germany)                  | Entropy-selected labels: head refit             |      100 | 0.633 |    0.000 | 0.641 | 0.624 | 0.633 |    0.000 |  1.000 |    1.000 |        0.633 |
| PTB-XL (Germany)                  | Proposed agent (random labels)                  |      100 | 0.731 |    0.009 | 0.693 | 0.705 | 0.905 |    0.023 |  1.621 |    0.499 |        0.875 |
| PTB-XL (Germany)                  | Proposed agent (half conformal-selected labels) |      100 | 0.742 |    0.010 | 0.708 | 0.720 | 0.899 |    0.036 |  1.584 |    0.554 |        0.868 |
| PTB-XL (Germany)                  | Random labels: recalibrate only                 |      200 | 0.682 |    0.000 | 0.679 | 0.671 | 0.898 |    0.008 |  1.985 |    0.289 |        0.695 |
| PTB-XL (Germany)                  | Random labels: case-mix correction              |      200 | 0.691 |    0.003 | 0.682 | 0.679 | 0.909 |    0.018 |  2.006 |    0.221 |        0.787 |
| PTB-XL (Germany)                  | Random labels: head refit                       |      200 | 0.743 |    0.008 | 0.724 | 0.729 | 0.893 |    0.024 |  1.489 |    0.576 |        0.863 |
| PTB-XL (Germany)                  | Random labels: AdaBN + head refit               |      200 | 0.745 |    0.008 | 0.727 | 0.731 | 0.888 |    0.021 |  1.465 |    0.590 |        0.858 |
| PTB-XL (Germany)                  | Entropy-selected labels: head refit             |      200 | 0.685 |    0.000 | 0.690 | 0.677 | 0.685 |    0.000 |  1.000 |    1.000 |        0.685 |
| PTB-XL (Germany)                  | Proposed agent (random labels)                  |      200 | 0.744 |    0.009 | 0.726 | 0.730 | 0.888 |    0.021 |  1.470 |    0.587 |        0.858 |
| PTB-XL (Germany)                  | Proposed agent (half conformal-selected labels) |      200 | 0.752 |    0.005 | 0.726 | 0.735 | 0.896 |    0.010 |  1.475 |    0.587 |        0.867 |
| Chapman-Shaoxing / Ningbo (China) | Source only                                     |        0 | 0.716 |  nan     | 0.762 | 0.608 | 0.871 |  nan     |  1.351 |    0.663 |        0.834 |
| Chapman-Shaoxing / Ningbo (China) | AdaBN (no labels)                               |        0 | 0.616 |  nan     | 0.729 | 0.512 | 0.784 |  nan     |  1.411 |    0.618 |        0.733 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: recalibrate only                 |       10 | 0.716 |    0.000 | 0.762 | 0.608 | 0.904 |    0.065 |  1.475 |    0.579 |        0.878 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: case-mix correction              |       10 | 0.828 |    0.029 | 0.796 | 0.706 | 0.921 |    0.065 |  1.290 |    0.733 |        0.910 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: head refit                       |       10 | 0.892 |    0.018 | 0.586 | 0.572 | 0.921 |    0.034 |  1.171 |    0.829 |        0.925 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: AdaBN + head refit               |       10 | 0.854 |    0.036 | 0.545 | 0.528 | 0.907 |    0.040 |  1.197 |    0.803 |        0.903 |
| Chapman-Shaoxing / Ningbo (China) | Entropy-selected labels: head refit             |       10 | 0.768 |    0.000 | 0.333 | 0.290 | 0.768 |    0.000 |  1.000 |    1.000 |        0.768 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (random labels)                  |       10 | 0.866 |    0.042 | 0.559 | 0.541 | 0.895 |    0.058 |  1.147 |    0.853 |        0.898 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (half conformal-selected labels) |       10 | 0.868 |    0.053 | 0.735 | 0.699 | 0.941 |    0.022 |  1.223 |    0.785 |        0.936 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: recalibrate only                 |       20 | 0.716 |    0.000 | 0.762 | 0.608 | 0.910 |    0.048 |  1.487 |    0.566 |        0.883 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: case-mix correction              |       20 | 0.884 |    0.009 | 0.813 | 0.752 | 0.920 |    0.033 |  1.100 |    0.901 |        0.916 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: head refit                       |       20 | 0.901 |    0.019 | 0.622 | 0.606 | 0.935 |    0.020 |  1.149 |    0.871 |        0.939 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: AdaBN + head refit               |       20 | 0.888 |    0.017 | 0.600 | 0.591 | 0.924 |    0.024 |  1.158 |    0.867 |        0.924 |
| Chapman-Shaoxing / Ningbo (China) | Entropy-selected labels: head refit             |       20 | 0.898 |    0.000 | 0.603 | 0.585 | 0.937 |    0.000 |  1.126 |    0.874 |        0.938 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (random labels)                  |       20 | 0.899 |    0.015 | 0.626 | 0.612 | 0.916 |    0.025 |  1.065 |    0.935 |        0.917 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (half conformal-selected labels) |       20 | 0.881 |    0.039 | 0.716 | 0.669 | 0.947 |    0.047 |  1.504 |    0.574 |        0.956 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: recalibrate only                 |       50 | 0.716 |    0.000 | 0.762 | 0.608 | 0.886 |    0.044 |  1.401 |    0.628 |        0.854 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: case-mix correction              |       50 | 0.898 |    0.013 | 0.793 | 0.773 | 0.920 |    0.035 |  1.097 |    0.911 |        0.919 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: head refit                       |       50 | 0.908 |    0.015 | 0.705 | 0.710 | 0.925 |    0.025 |  1.076 |    0.937 |        0.925 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: AdaBN + head refit               |       50 | 0.896 |    0.018 | 0.681 | 0.692 | 0.918 |    0.022 |  1.069 |    0.936 |        0.919 |
| Chapman-Shaoxing / Ningbo (China) | Entropy-selected labels: head refit             |       50 | 0.917 |    0.000 | 0.636 | 0.666 | 0.952 |    0.000 |  1.101 |    0.901 |        0.954 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (random labels)                  |       50 | 0.905 |    0.014 | 0.723 | 0.710 | 0.911 |    0.012 |  1.014 |    0.986 |        0.910 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (half conformal-selected labels) |       50 | 0.908 |    0.013 | 0.748 | 0.770 | 0.933 |    0.034 |  1.135 |    0.892 |        0.932 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: recalibrate only                 |      100 | 0.716 |    0.000 | 0.762 | 0.608 | 0.872 |    0.038 |  1.361 |    0.659 |        0.838 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: case-mix correction              |      100 | 0.916 |    0.005 | 0.790 | 0.799 | 0.921 |    0.008 |  1.012 |    0.988 |        0.920 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: head refit                       |      100 | 0.930 |    0.008 | 0.745 | 0.777 | 0.930 |    0.008 |  1.000 |    1.000 |        0.930 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: AdaBN + head refit               |      100 | 0.923 |    0.013 | 0.728 | 0.760 | 0.924 |    0.013 |  1.002 |    0.998 |        0.924 |
| Chapman-Shaoxing / Ningbo (China) | Entropy-selected labels: head refit             |      100 | 0.896 |    0.000 | 0.579 | 0.617 | 0.939 |    0.000 |  1.139 |    0.864 |        0.943 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (random labels)                  |      100 | 0.930 |    0.007 | 0.761 | 0.785 | 0.930 |    0.007 |  1.000 |    1.000 |        0.930 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (half conformal-selected labels) |      100 | 0.936 |    0.003 | 0.773 | 0.798 | 0.936 |    0.003 |  1.000 |    1.000 |        0.936 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: recalibrate only                 |      200 | 0.716 |    0.000 | 0.762 | 0.608 | 0.897 |    0.013 |  1.422 |    0.606 |        0.864 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: case-mix correction              |      200 | 0.916 |    0.006 | 0.792 | 0.798 | 0.920 |    0.008 |  1.009 |    0.991 |        0.919 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: head refit                       |      200 | 0.935 |    0.003 | 0.787 | 0.809 | 0.935 |    0.003 |  1.000 |    1.000 |        0.935 |
| Chapman-Shaoxing / Ningbo (China) | Random labels: AdaBN + head refit               |      200 | 0.934 |    0.004 | 0.782 | 0.804 | 0.934 |    0.004 |  1.000 |    1.000 |        0.934 |
| Chapman-Shaoxing / Ningbo (China) | Entropy-selected labels: head refit             |      200 | 0.903 |    0.000 | 0.573 | 0.595 | 0.945 |    0.000 |  1.130 |    0.873 |        0.949 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (random labels)                  |      200 | 0.933 |    0.004 | 0.782 | 0.799 | 0.933 |    0.004 |  1.000 |    1.000 |        0.933 |
| Chapman-Shaoxing / Ningbo (China) | Proposed agent (half conformal-selected labels) |      200 | 0.939 |    0.005 | 0.786 | 0.812 | 0.939 |    0.005 |  1.000 |    1.000 |        0.939 |
| Georgia (USA)                     | Source only                                     |        0 | 0.761 |  nan     | 0.763 | 0.759 | 0.769 |  nan     |  1.018 |    0.982 |        0.766 |
| Georgia (USA)                     | AdaBN (no labels)                               |        0 | 0.769 |  nan     | 0.772 | 0.766 | 0.776 |  nan     |  1.018 |    0.982 |        0.774 |
| Georgia (USA)                     | Random labels: recalibrate only                 |       10 | 0.761 |    0.000 | 0.763 | 0.759 | 0.949 |    0.069 |  2.005 |    0.365 |        0.916 |
| Georgia (USA)                     | Random labels: case-mix correction              |       10 | 0.751 |    0.007 | 0.754 | 0.749 | 0.947 |    0.080 |  2.045 |    0.353 |        0.915 |
| Georgia (USA)                     | Random labels: head refit                       |       10 | 0.651 |    0.083 | 0.653 | 0.627 | 0.917 |    0.168 |  2.544 |    0.114 |        0.475 |
| Georgia (USA)                     | Random labels: AdaBN + head refit               |       10 | 0.656 |    0.083 | 0.657 | 0.632 | 0.919 |    0.167 |  2.566 |    0.105 |        0.480 |
| Georgia (USA)                     | Entropy-selected labels: head refit             |       10 | 0.628 |    0.000 | 0.571 | 0.484 | 0.634 |    0.000 |  1.022 |    0.978 |        0.638 |
| Georgia (USA)                     | Proposed agent (random labels)                  |       10 | 0.763 |    0.005 | 0.765 | 0.761 | 0.945 |    0.079 |  1.982 |    0.376 |        0.911 |
| Georgia (USA)                     | Proposed agent (half conformal-selected labels) |       10 | 0.744 |    0.047 | 0.737 | 0.725 | 0.752 |    0.047 |  1.018 |    0.982 |        0.748 |
| Georgia (USA)                     | Random labels: recalibrate only                 |       20 | 0.761 |    0.000 | 0.763 | 0.759 | 0.908 |    0.058 |  1.533 |    0.583 |        0.879 |
| Georgia (USA)                     | Random labels: case-mix correction              |       20 | 0.765 |    0.013 | 0.762 | 0.760 | 0.890 |    0.030 |  1.423 |    0.645 |        0.861 |
| Georgia (USA)                     | Random labels: head refit                       |       20 | 0.747 |    0.027 | 0.741 | 0.736 | 0.886 |    0.105 |  1.571 |    0.559 |        0.850 |
| Georgia (USA)                     | Random labels: AdaBN + head refit               |       20 | 0.752 |    0.027 | 0.745 | 0.740 | 0.883 |    0.102 |  1.522 |    0.588 |        0.850 |
| Georgia (USA)                     | Entropy-selected labels: head refit             |       20 | 0.634 |    0.000 | 0.577 | 0.489 | 0.638 |    0.000 |  1.021 |    0.979 |        0.641 |
| Georgia (USA)                     | Proposed agent (random labels)                  |       20 | 0.750 |    0.022 | 0.749 | 0.742 | 0.850 |    0.089 |  1.332 |    0.717 |        0.825 |
| Georgia (USA)                     | Proposed agent (half conformal-selected labels) |       20 | 0.755 |    0.024 | 0.752 | 0.749 | 0.888 |    0.054 |  1.527 |    0.587 |        0.857 |
| Georgia (USA)                     | Random labels: recalibrate only                 |       50 | 0.761 |    0.000 | 0.763 | 0.759 | 0.915 |    0.024 |  1.513 |    0.579 |        0.885 |
| Georgia (USA)                     | Random labels: case-mix correction              |       50 | 0.770 |    0.004 | 0.763 | 0.764 | 0.918 |    0.028 |  1.570 |    0.561 |        0.884 |
| Georgia (USA)                     | Random labels: head refit                       |       50 | 0.756 |    0.019 | 0.745 | 0.746 | 0.898 |    0.028 |  1.488 |    0.576 |        0.858 |
| Georgia (USA)                     | Random labels: AdaBN + head refit               |       50 | 0.761 |    0.018 | 0.750 | 0.751 | 0.901 |    0.027 |  1.487 |    0.571 |        0.864 |
| Georgia (USA)                     | Entropy-selected labels: head refit             |       50 | 0.747 |    0.000 | 0.746 | 0.738 | 0.756 |    0.000 |  1.020 |    0.980 |        0.751 |
| Georgia (USA)                     | Proposed agent (random labels)                  |       50 | 0.776 |    0.004 | 0.769 | 0.769 | 0.909 |    0.023 |  1.523 |    0.568 |        0.876 |
| Georgia (USA)                     | Proposed agent (half conformal-selected labels) |       50 | 0.772 |    0.007 | 0.764 | 0.765 | 0.898 |    0.043 |  1.464 |    0.614 |        0.872 |
| Georgia (USA)                     | Random labels: recalibrate only                 |      100 | 0.761 |    0.000 | 0.763 | 0.759 | 0.918 |    0.035 |  1.549 |    0.562 |        0.887 |
| Georgia (USA)                     | Random labels: case-mix correction              |      100 | 0.762 |    0.006 | 0.754 | 0.756 | 0.911 |    0.021 |  1.489 |    0.599 |        0.877 |
| Georgia (USA)                     | Random labels: head refit                       |      100 | 0.760 |    0.004 | 0.750 | 0.753 | 0.913 |    0.027 |  1.504 |    0.549 |        0.880 |
| Georgia (USA)                     | Random labels: AdaBN + head refit               |      100 | 0.764 |    0.007 | 0.753 | 0.756 | 0.914 |    0.030 |  1.491 |    0.559 |        0.884 |
| Georgia (USA)                     | Entropy-selected labels: head refit             |      100 | 0.674 |    0.000 | 0.643 | 0.633 | 0.689 |    0.000 |  1.029 |    0.971 |        0.681 |
| Georgia (USA)                     | Proposed agent (random labels)                  |      100 | 0.762 |    0.007 | 0.752 | 0.754 | 0.907 |    0.026 |  1.467 |    0.582 |        0.877 |
| Georgia (USA)                     | Proposed agent (half conformal-selected labels) |      100 | 0.773 |    0.011 | 0.764 | 0.765 | 0.911 |    0.039 |  1.562 |    0.541 |        0.880 |
| Georgia (USA)                     | Random labels: recalibrate only                 |      200 | 0.761 |    0.000 | 0.763 | 0.759 | 0.909 |    0.019 |  1.474 |    0.601 |        0.879 |
| Georgia (USA)                     | Random labels: case-mix correction              |      200 | 0.769 |    0.004 | 0.765 | 0.764 | 0.915 |    0.020 |  1.500 |    0.591 |        0.883 |
| Georgia (USA)                     | Random labels: head refit                       |      200 | 0.776 |    0.008 | 0.769 | 0.769 | 0.906 |    0.028 |  1.432 |    0.599 |        0.884 |
| Georgia (USA)                     | Random labels: AdaBN + head refit               |      200 | 0.777 |    0.010 | 0.770 | 0.771 | 0.900 |    0.027 |  1.397 |    0.627 |        0.878 |
| Georgia (USA)                     | Entropy-selected labels: head refit             |      200 | 0.783 |    0.000 | 0.776 | 0.776 | 0.788 |    0.000 |  1.012 |    0.988 |        0.786 |
| Georgia (USA)                     | Proposed agent (random labels)                  |      200 | 0.776 |    0.008 | 0.769 | 0.770 | 0.900 |    0.027 |  1.400 |    0.625 |        0.878 |
| Georgia (USA)                     | Proposed agent (half conformal-selected labels) |      200 | 0.783 |    0.010 | 0.780 | 0.778 | 0.890 |    0.033 |  1.347 |    0.683 |        0.870 |