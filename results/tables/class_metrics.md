| Unseen site                       | Model                       | Class                 |   Sensitivity |   Specificity |   Sens @ 90% spec |   Sens @ 95% spec |   AUPRC |
|:----------------------------------|:----------------------------|:----------------------|--------------:|--------------:|------------------:|------------------:|--------:|
| PTB-XL (Germany)                  | Features + XGBoost          | Normal                |         0.698 |         0.797 |             0.555 |             0.410 |   0.786 |
| PTB-XL (Germany)                  | Features + XGBoost          | Rhythm / conduction   |         0.762 |         0.767 |             0.241 |             0.135 |   0.483 |
| PTB-XL (Germany)                  | Features + XGBoost          | Structural / ischemic |         0.564 |         0.942 |             0.651 |             0.540 |   0.789 |
| PTB-XL (Germany)                  | 1D ResNet                   | Normal                |         0.760 |         0.722 |             0.494 |             0.325 |   0.766 |
| PTB-XL (Germany)                  | 1D ResNet                   | Rhythm / conduction   |         0.695 |         0.814 |             0.368 |             0.204 |   0.527 |
| PTB-XL (Germany)                  | 1D ResNet                   | Structural / ischemic |         0.541 |         0.956 |             0.665 |             0.561 |   0.793 |
| PTB-XL (Germany)                  | Ensemble (XGBoost + ResNet) | Normal                |         0.737 |         0.765 |             0.547 |             0.392 |   0.790 |
| PTB-XL (Germany)                  | Ensemble (XGBoost + ResNet) | Rhythm / conduction   |         0.747 |         0.797 |             0.326 |             0.157 |   0.511 |
| PTB-XL (Germany)                  | Ensemble (XGBoost + ResNet) | Structural / ischemic |         0.562 |         0.954 |             0.682 |             0.582 |   0.807 |
| PTB-XL (Germany)                  | InceptionTime               | Normal                |         0.702 |         0.774 |             0.465 |             0.297 |   0.756 |
| PTB-XL (Germany)                  | InceptionTime               | Rhythm / conduction   |         0.706 |         0.808 |             0.449 |             0.282 |   0.574 |
| PTB-XL (Germany)                  | InceptionTime               | Structural / ischemic |         0.592 |         0.911 |             0.611 |             0.514 |   0.753 |
| Chapman-Shaoxing / Ningbo (China) | Features + XGBoost          | Normal                |         0.838 |         0.723 |             0.681 |             0.598 |   0.752 |
| Chapman-Shaoxing / Ningbo (China) | Features + XGBoost          | Rhythm / conduction   |         0.647 |         0.943 |             0.827 |             0.617 |   0.979 |
| Chapman-Shaoxing / Ningbo (China) | Features + XGBoost          | Structural / ischemic |         0.773 |         0.922 |             0.805 |             0.735 |   0.603 |
| Chapman-Shaoxing / Ningbo (China) | 1D ResNet                   | Normal                |         0.876 |         0.750 |             0.749 |             0.652 |   0.783 |
| Chapman-Shaoxing / Ningbo (China) | 1D ResNet                   | Rhythm / conduction   |         0.691 |         0.951 |             0.858 |             0.708 |   0.978 |
| Chapman-Shaoxing / Ningbo (China) | 1D ResNet                   | Structural / ischemic |         0.704 |         0.938 |             0.781 |             0.691 |   0.495 |
| Chapman-Shaoxing / Ningbo (China) | Ensemble (XGBoost + ResNet) | Normal                |         0.870 |         0.734 |             0.751 |             0.672 |   0.800 |
| Chapman-Shaoxing / Ningbo (China) | Ensemble (XGBoost + ResNet) | Rhythm / conduction   |         0.672 |         0.953 |             0.901 |             0.712 |   0.983 |
| Chapman-Shaoxing / Ningbo (China) | Ensemble (XGBoost + ResNet) | Structural / ischemic |         0.745 |         0.936 |             0.804 |             0.721 |   0.621 |
| Chapman-Shaoxing / Ningbo (China) | InceptionTime               | Normal                |         0.842 |         0.797 |             0.739 |             0.647 |   0.763 |
| Chapman-Shaoxing / Ningbo (China) | InceptionTime               | Rhythm / conduction   |         0.706 |         0.952 |             0.873 |             0.725 |   0.980 |
| Chapman-Shaoxing / Ningbo (China) | InceptionTime               | Structural / ischemic |         0.766 |         0.906 |             0.788 |             0.697 |   0.565 |
| Georgia (USA)                     | Features + XGBoost          | Normal                |         0.766 |         0.856 |             0.695 |             0.554 |   0.766 |
| Georgia (USA)                     | Features + XGBoost          | Rhythm / conduction   |         0.806 |         0.906 |             0.818 |             0.646 |   0.888 |
| Georgia (USA)                     | Features + XGBoost          | Structural / ischemic |         0.701 |         0.876 |             0.653 |             0.543 |   0.828 |
| Georgia (USA)                     | 1D ResNet                   | Normal                |         0.754 |         0.822 |             0.640 |             0.498 |   0.722 |
| Georgia (USA)                     | 1D ResNet                   | Rhythm / conduction   |         0.704 |         0.921 |             0.762 |             0.624 |   0.861 |
| Georgia (USA)                     | 1D ResNet                   | Structural / ischemic |         0.732 |         0.855 |             0.672 |             0.537 |   0.825 |
| Georgia (USA)                     | Ensemble (XGBoost + ResNet) | Normal                |         0.775 |         0.842 |             0.697 |             0.554 |   0.763 |
| Georgia (USA)                     | Ensemble (XGBoost + ResNet) | Rhythm / conduction   |         0.766 |         0.920 |             0.837 |             0.650 |   0.892 |
| Georgia (USA)                     | Ensemble (XGBoost + ResNet) | Structural / ischemic |         0.724 |         0.873 |             0.690 |             0.558 |   0.838 |
| Georgia (USA)                     | InceptionTime               | Normal                |         0.737 |         0.832 |             0.629 |             0.469 |   0.710 |
| Georgia (USA)                     | InceptionTime               | Rhythm / conduction   |         0.692 |         0.911 |             0.724 |             0.573 |   0.845 |
| Georgia (USA)                     | InceptionTime               | Structural / ischemic |         0.749 |         0.850 |             0.671 |             0.536 |   0.814 |