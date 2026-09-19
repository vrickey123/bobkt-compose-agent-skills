```kotlin
package com.example.feature.foo.ui

import androidx.lifecycle.ViewModel
import com.example.feature.foo.domain.GetFooUseCase
import dagger.hilt.android.lifecycle.HiltViewModel
import javax.inject.Inject

@HiltViewModel
class FeatureViewModel @Inject constructor(
    private val getFoo: GetFooUseCase,
) : ViewModel()
```